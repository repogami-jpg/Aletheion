from pathlib import Path
import os, time, gc, math, logging, subprocess, json, requests, re
from typing import List, Dict, Any, Optional, Generator
import torch
import numpy as np
import soundfile as sf
import torchaudio
from transformers import WhisperProcessor, WhisperForConditionalGeneration
from tqdm import tqdm
from functools import lru_cache
import random
import psutil

dst = Path("/home/ubuntu/Aletheion_v21.py")

os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

WHISPER_MODEL = "openai/whisper-large-v3"
DEVICE = "cuda"
DTYPE = torch.float16
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True

TRANSCRIBE_BATCH = 4
SAMPLE_RATE = 16000
CHUNK_SEC = 30
OVERLAP_SEC = 2
SEGMENT_SEC = 1800

BASE_DIR = Path("C:/翻訳/文章")
EN_DIR = BASE_DIR / "英語"
JA_DIR = BASE_DIR / "日本語"
LOG_DIR = BASE_DIR / "logs"

for d in [EN_DIR, JA_DIR, LOG_DIR]:
    d.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / f"run_{int(time.time())}.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# ==============================================================================
# LLM呼び出しキャッシュ (LRUキャッシュとして実装)
# ==============================================================================
@lru_cache(maxsize=500)
def cached_safe_call_model(prompt: str, max_retries: int = 2) -> Optional[str]:
    timeout = 20 if len(prompt) < 500 else 90

    for attempt in range(max_retries + 1):
        try:
            res = requests.post("http://127.0.0.1:5001/v1/chat/completions", json={
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 1024, "temperature": 0.0
            }, timeout=timeout)
            res.raise_for_status()
            data = res.json()
            output = clean_llm_output(data["choices"][0]["message"]["content"])
            return output
        except requests.exceptions.Timeout:
            logging.warning(f"[safe_call_model WARNING] Attempt {attempt+1}: Request timed out after {timeout}s.")
        except requests.exceptions.RequestException as e:
            logging.warning(f"[safe_call_model WARNING] Attempt {attempt+1}: Request failed: {e}")
        except (KeyError, IndexError) as e:
            logging.warning(f"[safe_call_model WARNING] Attempt {attempt+1}: Invalid LLM response format: {e}")
        time.sleep(2 ** attempt + random.uniform(0.5, 1.5))
    logging.error(f"[safe_call_model ERROR] All {max_retries+1} attempts failed for prompt: {prompt[:100]}...")
    return None

# ==============================================================================
# 1. GPU Utilities
# ==============================================================================
_last_gpu_temp_check_time = 0
_last_gpu_temp = None

def get_gpu_temp() -> Optional[int]:
    global _last_gpu_temp_check_time, _last_gpu_temp
    if time.time() - _last_gpu_temp_check_time < 10 and _last_gpu_temp is not None:
        return _last_gpu_temp
    try:
        output = subprocess.check_output(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"], encoding="utf-8")
        _last_gpu_temp = int(output.strip())
        _last_gpu_temp_check_time = time.time()
        return _last_gpu_temp
    except:
        _last_gpu_temp = None
        return None

def gpu_wait():
    temp = get_gpu_temp()
    if temp is None: return
    if temp >= 75:
        logging.warning(f"[GPU WARNING] GPU temperature {temp}C is high. Sleeping for 10 seconds.")
        time.sleep(10)
    elif temp >= 70: time.sleep(1)

def calculate_eta(remaining_count: int, history: List[float]) -> Optional[float]:
    if not history or remaining_count <= 0: return None
    recent_history = history[-10:]
    avg_time = sum(recent_history) / len(recent_history)
    return avg_time * remaining_count

def format_eta(seconds: Optional[float]) -> str:
    if seconds is None or seconds < 0: return "Calculating..."
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    return f"{hrs}h {mins}m"

# ==============================================================================
# 2. Audio Utilities
# ==============================================================================
def get_audio_info(path: Path) -> tuple[int, int]:
    info = sf.info(str(path))
    return info.frames, info.samplerate

def split_segments(total_frames: int, original_sr: int) -> List[tuple[int, float, float]]:
    total_sec = total_frames / original_sr
    segments = []
    for i in range(math.ceil(total_sec / SEGMENT_SEC)):
        start_sec = i * SEGMENT_SEC
        end_sec = min((i + 1) * SEGMENT_SEC, total_sec)
        segments.append((i, start_sec, end_sec))
    return segments

def batch_lines(lines: List[str], batch_size: int) -> Generator[List[str], None, None]:
    for i in range(0, len(lines), batch_size):
        yield lines[i:i + batch_size]

# ==============================================================================
# 3. LLM Interaction & Terminology (Tier 1 Safety Enhanced)
# ==============================================================================
TERM_RULES = [
    {"pattern": r"\bArtemis\b", "replace": "アルテミス", "context": None, "priority": 0},
    {"pattern": r"\bFravor\b", "replace": "フレイバー", "context": None, "priority": 0},
    {"pattern": r"\bGraves\b", "replace": "グレイブス", "context": None, "priority": 0},
    {"pattern": r"\bImmaculate Constellation\b", "replace": "イマキュレート・コンステレーション", "context": None, "priority": 0},
    {"pattern": r"\bAARO\b", "replace": "全領域異常解決局", "context": None, "priority": 0},
    {"pattern": r"\bGrusch\b", "replace": "グルシュ", "context": None, "priority": 0},
    {"pattern": r"\bElizondo\b", "replace": "エリゾンド", "context": None, "priority": 0},
    {"pattern": r"\bMellon\b", "replace": "メロン", "context": None, "priority": 0},
    {"pattern": r"\bUAP\b|\bUFO\b", "replace": "未確認異常現象", "context": None, "priority": 10},
    {"pattern": r"\bcraft\b", "replace": "機体", "context": "military", "priority": 5}, 
    {"pattern": r"\bcraft\b", "replace": "工芸品", "context": "general", "priority": 1}, 
    {"pattern": r"\bnuclear\b", "replace": "核", "context": None, "priority": 0},
    {"pattern": r"\bfact\b", "replace": "事実", "context": None, "priority": 0},
    {"pattern": r"\byield back\b", "replace": "質問時間を返す", "context": "congress", "priority": 8},
    {"pattern": r"\bclassified\b", "replace": "機密", "context": "government", "priority": 7},
    {"pattern": r"\bspecial access program\b", "replace": "特別アクセスプログラム", "context": "government", "priority": 7},
    {"pattern": r"\boversight\b", "replace": "監視", "context": "congress", "priority": 8},
    {"pattern": r"\bcommittee\b", "replace": "委員会", "context": "congress", "priority": 8},
    {"pattern": r"\bchairwoman\b", "replace": "委員長", "context": "congress", "priority": 8},
    {"pattern": r"\branking member\b", "replace": "筆頭委員", "context": "congress", "priority": 8},
]

def apply_term_rules(text: str, context: Optional[str] = None) -> str:
    """
    改善点: KeyError耐性の確保と優先順位ランクの厳格化。
    """
    context_rank = {
        "military": 4,
        "government": 3,
        "congress": 3,
        "general": 2,
        None: 1
    }
    
    def get_rule_score(rule):
        p = rule.get("priority", 0)
        c = context_rank.get(rule.get("context"), 1)
        match_bonus = 10 if context and rule.get("context") == context else 0
        return p + c + match_bonus

    sorted_rules = sorted(TERM_RULES, key=get_rule_score, reverse=True)
    
    applied_text = text
    current_context_rank = context_rank.get(context, 1)
    
    for rule in sorted_rules:
        rule_context = rule.get("context")
        if rule_context is None or rule_context == context or context_rank.get(rule_context, 1) <= current_context_rank:
            applied_text = re.sub(rule["pattern"], rule["replace"], applied_text, flags=re.IGNORECASE)
    return applied_text

def is_english(text: str, threshold: float = 0.5) -> bool:
    """
    改善点: 英語略称（UAP, NASA等）による誤検知を抑制する複合判定。
    理由: 日本語が1文字でも含まれていれば「翻訳済み」とみなし、略称多発によるリトライ地獄を防ぐ。
    """
    if not text or not text.strip(): return False
    
    has_japanese = bool(re.search(r'[\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FFF]', text))
    if has_japanese:
        return False
    
    total_chars = len(text)
    alpha_chars = len(re.findall(r'[a-zA-Z]', text))
    if total_chars > 0 and (alpha_chars / total_chars) > threshold:
        return True
    return False

def clean_llm_output(text: str) -> str:
    if not text: return ""
    text = re.sub(r"<\|.*?\|>", "", text)
    noise_keywords = ["修正後", "修正理由", "解説:", "Note:", "Translation:", "**", "---"]
    lines = text.splitlines()
    clean_lines = [l.strip() for l in lines if l.strip() and not any(kw in l for kw in noise_keywords)]
    return "\n".join(clean_lines).strip()

# ==============================================================================
# 4. Context Management (Summary Memory)
# ==============================================================================
class SummaryMemory:
    def __init__(self, max_keywords: int = 100):
        self.keywords: List[str] = []
        self.max_keywords = max_keywords

    def add_lines(self, lines: List[str]):
        extracted_keywords = set()
        for line in lines:
            matches = re.findall(r"\b([A-Z][a-zA-Z]+)\s+(said|stated|asked|testified)\b", line)
            for name, verb in matches:
                extracted_keywords.add(f"{name} {verb}")

            matches = re.findall(r"\b[A-Z][a-zA-Z]+\b", line)
            extracted_keywords.update(m for m in matches if m not in ["The", "A", "Is", "Are", "And", "Or", "But"])
            
            for rule in TERM_RULES:
                if rule["context"] in ["congress", "government"]:
                    if re.search(rule["pattern"], line, flags=re.IGNORECASE):
                        extracted_keywords.add(rule["replace"])
                elif rule["context"] is None and rule["priority"] > 0:
                    if re.search(rule["pattern"], line, flags=re.IGNORECASE):
                        extracted_keywords.add(rule["replace"])
        
        uap_terms = [k for k in extracted_keywords if "UAP" in k or "UFO" in k or "未確認異常現象" in k]
        if uap_terms:
            extracted_keywords.add("未確認異常現象")
            for term in uap_terms: extracted_keywords.discard(term)

        self.keywords.extend(list(extracted_keywords))
        self.keywords = list(set(self.keywords))
        self.keywords = self.keywords[-self.max_keywords:]

    def get_context_string(self) -> str:
        if not self.keywords: return ""
        return "前後の重要なキーワード: " + ", ".join(self.keywords) + "\n"

# ==============================================================================
# 5. Processing Utilities
# ==============================================================================
def clean_whisper_output(lines: List[str]) -> List[str]:
    cleaned = []
    prev = ""
    for line in lines:
        l = line.strip()
        if not l or l == prev: continue
        if len(l) <= 3 and not re.search(r"[A-Za-z]", l): continue
        cleaned.append(l)
        prev = l
    return cleaned

def remove_repetition(lines: List[str]) -> List[str]:
    if not lines: return []
    res = [lines[0]]
    for i in range(1, len(lines)):
        if lines[i] != lines[i-1]: res.append(lines[i])
    return res

def merge_sentences(texts: List[str], max_len: int = 120) -> List[str]:
    merged = []
    buffer = ""
    for t in texts:
        t = t.strip()
        if not t: continue
        if buffer: buffer += " " + t
        else: buffer = t
        if re.search(r'[.!?][""]?$|\.{3}$', buffer) or len(buffer) > max_len:
            merged.append(buffer.strip())
            buffer = ""
    if buffer: merged.append(buffer.strip())
    return merged

def stitch_incomplete_sentences(lines: List[str]) -> List[str]:
    if not lines: return []
    cleaned = [lines[0]]
    for i in range(1, len(lines)):
        curr = lines[i]
        prev = cleaned[-1]
        if curr in prev or prev in curr: continue
        words_prev = prev.split()
        words_curr = curr.split()
        match_len = 0
        for k in range(1, min(len(words_prev), len(words_curr)) + 1):
            if words_prev[-k:] == words_curr[:k]:
                match_len = k
        if match_len > 0:
            new_line = " ".join(words_prev + words_curr[match_len:])
            cleaned[-1] = new_line
        else:
            cleaned.append(curr)
    return cleaned

# ==============================================================================
# 6. Whisper Engine
# ==============================================================================
class WhisperEngine:
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.model = None
        self.processor = WhisperProcessor.from_pretrained(model_name)

    def load(self):
        self.model = WhisperForConditionalGeneration.from_pretrained(
            self.model_name, torch_dtype=DTYPE
        ).to(DEVICE)
        self.model.generation_config.language = "en"
        self.model.generation_config.task = "transcribe"
        self.model.eval()

    def unload(self):
        if self.model:
            del self.model
            self.model = None
        gc.collect()
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()

    def transcribe_batch(self, batch: List[np.ndarray]) -> List[str]:
        inputs = self.processor(batch, sampling_rate=SAMPLE_RATE, return_tensors="pt", padding=True, return_attention_mask=True)
        feats = inputs.input_features.to(DEVICE, dtype=DTYPE)
        attention_mask = inputs.attention_mask.to(DEVICE)
        with torch.inference_mode():
            ids = self.model.generate(
                feats, attention_mask=attention_mask, max_new_tokens=300, do_sample=False,
                temperature=0.0, num_beams=1, no_repeat_ngram_size=3, repetition_penalty=1.05,
                condition_on_prev_tokens=False
            )
        return self.processor.batch_decode(ids, skip_special_tokens=True)

def transcribe_segment_with_engine(file_path: Path, start_sec: float, end_sec: float, original_sr: int, engine: WhisperEngine) -> List[str]:
    duration = end_sec - start_sec
    total_chunks = math.ceil(duration / CHUNK_SEC)
    results = []
    
    all_chunks = []
    for i in range(total_chunks):
        chunk_start_sec = max(start_sec, start_sec + (i * CHUNK_SEC) - OVERLAP_SEC)
        chunk_end_sec = min(start_sec + ((i + 1) * CHUNK_SEC), end_sec)
        start_frame = int(chunk_start_sec * original_sr)
        frames_to_read = int((chunk_end_sec - chunk_start_sec) * original_sr)
        chunk, sr = sf.read(str(file_path), start=start_frame, frames=frames_to_read)
        if len(chunk.shape) > 1: chunk = chunk.mean(axis=1)
        chunk = np.clip(chunk * 1.5, -1.0, 1.0)
        max_val = np.max(np.abs(chunk))
        if max_val > 0.01: chunk = chunk / max_val
        if sr != SAMPLE_RATE:
            chunk = torchaudio.functional.resample(torch.from_numpy(chunk).float(), sr, SAMPLE_RATE).numpy()
        if len(chunk) < CHUNK_SEC * SAMPLE_RATE:
            chunk = np.pad(chunk, (0, CHUNK_SEC * SAMPLE_RATE - len(chunk)), mode="constant")
        all_chunks.append(chunk)

    for b in tqdm(range(0, total_chunks, TRANSCRIBE_BATCH), desc="Whisper", ncols=80, leave=False):
        gpu_wait()
        batch = all_chunks[b:b + TRANSCRIBE_BATCH]
        texts = engine.transcribe_batch(batch)
        for i, t in enumerate(texts):
            results.append((b + i, t.strip()))
            
    results.sort()
    raw = [t for _, t in results if t]
    raw = clean_whisper_output(raw)
    raw = remove_repetition(raw)
    raw = merge_sentences(raw)
    
    fixed = []
    for chunk in batch_lines(raw, 20):
        term_list_for_whisper = ", ".join([r["replace"] for r in TERM_RULES if r["context"] is None or r["context"] == "military" or r["context"] == "government"])
        whisper_fix_prompt = f"あなたは英語の誤認識修正AIです。以下の英文を修正してください。追加・省略禁止。特に以下の用語に注意してください: {term_list_for_whisper}\n\n" + "\n".join(chunk)
        
        out = cached_safe_call_model(whisper_fix_prompt)
        if out:
            out_lines = [l.strip() for l in out.splitlines() if l.strip()]
            if len(out_lines) == len(chunk):
                fixed.extend(out_lines)
            else:
                logging.warning(f"[Whisper Correction] LLM output line count mismatch. Applying TERM_RULES to original chunk.")
                fixed.extend([apply_term_rules(l, context="military") for l in chunk])
        else:
            logging.warning(f"[Whisper Correction] LLM call failed. Applying TERM_RULES to original chunk.")
            fixed.extend([apply_term_rules(l, context="military") for l in chunk])
    return fixed

# ==============================================================================
# 7. Integrated Translation Pipeline (Tier 1 Safety Enhanced)
# ==============================================================================
def _get_honorific_prompt(speaker_type: str) -> str:
    if speaker_type == "congress_member":
        return "議会メンバーの発言として、丁寧な「です・ます」調で翻訳してください。"
    elif speaker_type == "witness":
        return "証人の発言として、丁寧な「です・ます」調で翻訳してください。"
    elif speaker_type == "military":
        return "軍人の発言として、やや硬めの「です・ます」調で翻訳してください。"
    else:
        return "自然な「です・ます」調で翻訳してください。"

def _translate_chunk(english_chunk: List[str], summary_memory: SummaryMemory, honorific_prompt: str) -> Optional[List[str]]:
    """
    改善点: 動的な行数指定。
    理由: 最終チャンクが8行未満の場合でも、LLMに正しい行数を出力させるため。
    """
    context_str = summary_memory.get_context_string()
    num_lines = len(english_chunk)
    
    translate_prompt = (
        "### 任務\n"
        f"以下の英文を、行数と意味を完全に維持して日本語に翻訳してください。{honorific_prompt}\n\n"
        "### 制約事項\n"
        f"- 入力と同じ行数（必ず {num_lines} 行）で出力すること。空行での調整は禁止。\n"
        "- 翻訳以外の解説、挨拶、注釈は一切禁止。\n"
        "- 固有名詞や専門用語は文脈を考慮して適切に扱うこと。\n"
        f"### 文脈情報\n{context_str}\n"
        "### 入力テキスト\n"
        + "\n".join(english_chunk)
    )
    
    llm_output = cached_safe_call_model(translate_prompt)
    if llm_output:
        output_lines = [l.strip() for l in llm_output.splitlines() if l.strip()]
        if len(output_lines) == num_lines:
            english_line_count = sum(1 for l in output_lines if is_english(l, threshold=0.8))
            if english_line_count <= num_lines // 2:
                return output_lines
    return None

def _refine_chunk(japanese_chunk: List[str]) -> Optional[List[str]]:
    """
    改善点: リファイン範囲を「文体・語尾・読点」に厳格に限定。
    理由: LLMによる勝手な要約や接続詞の追加（意味改変）を封じ込めるため。
    """
    num_lines = len(japanese_chunk)
    refine_prompt = (
        "### 任務\n"
        "以下の日本語テキストの文体を調整してください。\n\n"
        "### 修正範囲（これ以外は一切の変更を禁止）\n"
        "- 文体（です・ます調）の統一\n"
        "- 語尾の調整（自然な結びにする）\n"
        "- 読点（、）の適切な配置\n\n"
        "### 禁止事項\n"
        "- 要約、情報の補完、接続詞の勝手な追加、情報の削除を厳禁します。\n"
        "- 固有名詞や専門用語（未確認異常現象、機密など）は一切変更しないでください。\n"
        f"- 必ず入力と同じ行数（{num_lines} 行）で出力してください。\n\n"
        "### 入力テキスト\n"
        + "\n".join(japanese_chunk)
    )
    llm_output = cached_safe_call_model(refine_prompt)
    if llm_output:
        output_lines = [l.strip() for l in llm_output.splitlines() if l.strip()]
        if len(output_lines) == num_lines:
            return output_lines
    return None

def process_translation_pipeline(
    english_lines: List[str], summary_memory: SummaryMemory, 
    tracker: "ProgressTracker", controller: "AdaptiveController"
) -> List[str]:
    final_lines = []
    honorific = _get_honorific_prompt("congress_member")
    
    for chunk_idx, chunk in enumerate(batch_lines(english_lines, 8)):
        tracker.progress["stats"]["processed_chunks"] += 1
        metrics = {"idx": chunk_idx, "retry": 0, "fail": None, "score": 100}
        
        translated = None
        for r_count in range(2):
            res = _translate_chunk(chunk, summary_memory, honorific)
            if res and len(res) == len(chunk):
                if any(is_english(l) for l in res):
                    tracker.progress["failure_stats"]["E_RES"] += 1
                    metrics["fail"] = "E_RES"
                elif any(res.count(l) > 2 for l in set(res)):
                    tracker.progress["failure_stats"]["H_LOOP"] += 1
                    metrics["fail"] = "H_LOOP"
                else:
                    translated = res
                    break
            else:
                tracker.progress["failure_stats"]["T_OUT"] += 1
                metrics["fail"] = "T_OUT"
            
            metrics["retry"] = r_count + 1
            tracker.progress["stats"]["total_retries"] += 1
            time.sleep(2 * (r_count + 1))

        if not translated:
            tracker.progress["failure_stats"]["X_RTY"] += 1
            metrics["fail"] = "X_RTY"
            metrics["score"] = 0
            final_lines.extend([f"[FAIL] {l}" for l in chunk])
        else:
            refined = _refine_chunk(translated)
            final_lines.extend(refined if refined else translated)
            if not refined:
                tracker.progress["failure_stats"]["R_FAIL"] += 1

        tracker.log_quality_event(metrics)
        tracker.save()
        
    return final_lines

# ==============================================================================
# 8. State Management & Observability (Integrated & Safety Optimized)
# ==============================================================================
class ProgressTracker:
    def __init__(self, file_stem: str):
        self.file_stem = file_stem
        self.path = LOG_DIR / f"{file_stem}_progress.json"
        self.metrics_path = LOG_DIR / f"{file_stem}_quality_metrics.jsonl"
        self.last_save_time = 0
        self.save_interval = 60
        self.progress: Dict[str, Any] = {
            "segments": {}, "avg_whisper_time": 60.0, "avg_translate_time": 60.0,
            "stats": {"total_retries": 0, "total_timeouts": 0, "processed_chunks": 0},
            "failure_stats": {"T_OUT": 0, "L_MIS": 0, "E_RES": 0, "H_LOOP": 0, "X_RTY": 0, "R_FAIL": 0, "W_SUS": 0, "G_HOT": 0}
        }
        self._auto_recover()

    def _auto_recover(self):
        """起動時の自動復旧: .json が破損していれば .bak から復元"""
        bak_path = self.path.with_suffix(".bak")
        try:
            if self.path.exists():
                with open(self.path, "r", encoding="utf-8") as f:
                    self.progress.update(json.load(f))
            elif bak_path.exists():
                logging.warning(f"[Recovery] progress.json missing. Restoring from {bak_path.name}")
                with open(bak_path, "r", encoding="utf-8") as f:
                    self.progress.update(json.load(f))
        except Exception as e:
            if bak_path.exists():
                logging.error(f"[Recovery] JSON corrupt. Forcing restore from .bak: {e}")
                with open(bak_path, "r", encoding="utf-8") as f:
                    self.progress.update(json.load(f))

    def save(self, force=False):
        """アトミック保存 & 頻度制限"""
        now = time.time()
        if not force and (now - self.last_save_time) < self.save_interval:
            return
        
        temp_path = self.path.with_suffix(".tmp")
        bak_path = self.path.with_suffix(".bak")
        try:
            save_data = {k: v for k, v in self.progress.items() if k != "summary_memory_object"}
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            if self.path.exists():
                os.replace(self.path, bak_path)
            os.replace(temp_path, self.path)
            self.last_save_time = now
        except Exception as e:
            logging.error(f"[I/O Error] Atomic save failed: {e}")

    def log_quality_event(self, metrics: Dict[str, Any]):
        """軽量jsonl追記: 11時間運用でも肥大化しないようキーを絞り込み"""
        metrics["ts"] = int(time.time())
        metrics["temp"] = get_gpu_temp()
        try:
            with open(self.metrics_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(metrics, ensure_ascii=False) + "\n")
        except: pass

    def classify_failure(self, f_type: str):
        """障害の種類を統計的に分類。"""
        if f_type in self.progress["failure_stats"]:
            self.progress["failure_stats"][f_type] += 1
            self.save()

    def get_segment_status(self, idx: int, stage: str) -> Dict[str, Any]:
        idx_str = str(idx)
        if idx_str not in self.progress["segments"]:
            self.progress["segments"][idx_str] = {"whisper": {"status": "pending"}, "translate": {"status": "pending"}}
        return self.progress["segments"][idx_str].get(stage, {"status": "pending"})

    def update_segment_status(self, idx: int, stage: str, status: str, **kwargs):
        idx_str = str(idx)
        if idx_str not in self.progress["segments"]:
            self.progress["segments"][idx_str] = {"whisper": {"status": "pending"}, "translate": {"status": "pending"}}
        self.progress["segments"][idx_str][stage] = {"status": status, **kwargs}
        self.save()

    def get_summary_memory(self) -> SummaryMemory:
        return self.progress.get("summary_memory_object", SummaryMemory())

    def print_final_summary(self):
        """最終品質レポートの出力"""
        s = self.progress["stats"]
        fs = self.progress["failure_stats"]
        print("\n" + "="*50)
        print(f"  品質サマリー: {self.file_stem}")
        print("="*50)
        print(f"  処理チャンク数: {s['processed_chunks']}")
        print(f"  累積リトライ: {s['total_retries']}")
        print("\n  障害分類統計 (Failure Taxonomy)")
        print("-"*50)
        for k, v in fs.items():
            print(f"  {k:6}: {v:4} 回")
        print("="*50 + "\n")

# ==============================================================================
# 9. Long Run Benchmark Layer (Multi-Factor Correlation)
# ==============================================================================
class BenchmarkManager:
    """
    11時間運用におけるVRAM断片化、RAMリーク、処理速度の劣化を定量観測する。
    """
    def __init__(self, file_stem: str):
        self.bench_path = LOG_DIR / f"{file_stem}_stability_bench.jsonl"
        self.start_time = time.time()
        self.max_vram_res = 0.0
        self.baseline_latency = None
        self.pre_ec_res = 0.0
        self.last_latency = 0.0
        self._f = open(self.bench_path, "a", encoding="utf-8")

    def log_metrics(self, chunk_idx: int, stage: str, elapsed: float, controller: "AdaptiveController"):
        """
        改善点: 単独の比率ではなく、遅延増加やReserved増殖との相関を記録。
        理由: PyTorch caching allocator の挙動を正確に把握し、誤判定を防ぐため。
        """
        alloc = torch.cuda.memory_allocated() / (1024**2)
        res = torch.cuda.memory_reserved() / (1024**2)
        frag = (res - alloc) / res if res > 0 else 0
        self.max_vram_res = max(self.max_vram_res, res)
        
        if self.baseline_latency is None and stage == "pipeline":
            self.baseline_latency = elapsed
        latency_growth = (elapsed / self.baseline_latency) if self.baseline_latency else 1.0
        self.last_latency = elapsed
        
        ec_improvement = (self.pre_ec_res - res) if self.pre_ec_res > 0 else 0
        self.pre_ec_res = 0

        metrics = {
            "idx": chunk_idx, "stage": stage, "sec": round(elapsed, 2),
            "v_alloc": round(alloc, 1), "v_res": round(res, 1), "frag": round(frag, 3),
            "ram": round(psutil.Process().memory_info().rss / (1024**2), 1),
            "lat_growth": round(latency_growth, 2),
            "ec_impro": round(ec_improvement, 1),
            "temp": get_gpu_temp(), "degrade": controller.degrade_mode,
            "t_off": controller.timeout_offset, "gc": controller.audit.get("gc_count", 0),
            "ts": int(time.time() - self.start_time)
        }
        
        self._f.write(json.dumps(metrics) + "\n")
        self._f.flush()

    def close(self):
        if self._f: self._f.close()

# ==============================================================================
# 10. Adaptive Controller (Multi-Factor Heuristics & Hysteresis)
# ==============================================================================
class AdaptiveController:
    def __init__(self):
        self.degrade_mode = False
        self.consecutive_success = 0
        self.success_threshold = 10
        self.last_recovery_time = 0
        self.recovery_cooldown = 900
        self.whisper_batch_size = TRANSCRIBE_BATCH
        self.timeout_offset = 0
        self.max_timeout_offset = 120
        self.audit = {
            "degrade_entries": 0, "total_degrade_sec": 0, "last_entry": 0,
            "recovery_success": 0, "gc_count": 0, "ec_count": 0,
            "total_retry": 0, "total_timeout": 0
        }

    def monitor_and_adjust(self, tracker: ProgressTracker, bench: BenchmarkManager):
        """
        改善点: 複数指標(Reserved, Frag, Latency)による断片化確定判定。
        理由: fragmentation ratio 単独での過剰反応を抑え、実質的な性能低下を防ぐため。
        """
        now = time.time()
        fs = tracker.progress.get("failure_stats", {})
        
        # 1. デグレードモードへの突入条件
        if fs.get("X_RTY", 0) >= 3 and not self.degrade_mode:
            logging.warning("[Adaptive] Entering CONSERVATIVE MODE: Protecting VRAM and Timeouts.")
            self.degrade_mode = True
            self.timeout_offset = 60
            self.consecutive_success = 0
            self.audit["degrade_entries"] += 1
            self.audit["last_entry"] = now

        # 2. 段階的復帰 (Hysteresis)
        if self.degrade_mode and self.consecutive_success >= self.success_threshold:
            logging.info("[Adaptive] Stability confirmed. Gradually exiting CONSERVATIVE MODE.")
            self.degrade_mode = False
            self.timeout_offset = max(0, self.timeout_offset - 30)
            self.consecutive_success = 0
            self.audit["total_degrade_sec"] += (now - self.audit["last_entry"])
            self.audit["recovery_success"] += 1

        # 3. リソース回復 (Cooldown厳守)
        if (now - self.last_recovery_time) > self.recovery_cooldown:
            temp = get_gpu_temp()
            
            # 複数指標による断片化確定判定
            res = torch.cuda.memory_reserved() / (1024**2)
            alloc = torch.cuda.memory_allocated() / (1024**2)
            frag = (res - alloc) / res if res > 0 else 0
            is_fragmented = (res > 7500 and frag > 0.3) or (frag > 0.5 and bench.pre_ec_res == 0)
            
            if is_fragmented:
                logging.warning(f"[Adaptive] High Fragmentation Detected: Res={res:.1f}MB, Frag={frag:.2f}")
                bench.pre_ec_res = res
                gc.collect()
                torch.cuda.empty_cache()
                self.audit["ec_count"] += 1
                self.last_recovery_time = now
            elif temp and temp >= 75:
                if self.whisper_batch_size > 1:
                    logging.info(f"[Adaptive] Thermal Throttle: Batch {self.whisper_batch_size} -> {self.whisper_batch_size-1}")
                    self.whisper_batch_size -= 1
                self.last_recovery_time = now
            elif fs.get("H_LOOP", 0) > 3:
                logging.info("[Adaptive] Memory Cleanup: Executing throttled GC.")
                gc.collect()
                torch.cuda.empty_cache()
                self.audit["gc_count"] += 1
                self.last_recovery_time = now

    def print_stability_report(self, elapsed_h: float, bench: BenchmarkManager):
        """
        4h/8h/11h 時点での安定性診断レポート。
        """
        print(f"\n--- Stability & Correlation Report ({elapsed_h:.1f}h) ---")
        print(f"  Max VRAM Reserved: {bench.max_vram_res:.1f} MB")
        print(f"  Latency Correlation: {bench.baseline_latency:.2f}s -> {bench.last_latency:.2f}s")
        print(f"  Degrade Mode: {self.audit['degrade_entries']} entries, {self.audit['total_degrade_sec']/60:.1f} min total")
        print(f"  Resource Recovery: GC {self.audit['gc_count']} | EmptyCache {self.audit['ec_count']}")
        print(f"  Stability Score: {max(0, 100 - (self.audit['total_retry']*2 + self.audit['degrade_entries']*10)):.1f}/100")
        print("---\n")

# ==============================================================================
# 11. Main Logic
# ==============================================================================
def start_kobold():
    print("KoboldCPP の応答を待機中...")
    for _ in range(30):
        try:
            res = requests.get("http://127.0.0.1:5001/v1/models", timeout=2)
            if res.status_code == 200:
                print("KoboldCPP 起動確認完了")
                return True
        except: pass
        time.sleep(2)
    return False

def stop_kobold():
    print("KoboldCPP 停止中...")
    time.sleep(1)

def merge_files(base: str, dir_path: Path, suffix: str) -> Path:
    parts = sorted(dir_path.glob(f"{base}_part*_{suffix}.txt"))
    merged_content = []
    prev = None
    for p in parts:
        with open(p, encoding="utf-8") as f:
            for line in f:
                l = line.strip()
                if l and l != prev:
                    merged_content.append(l)
                    prev = l
    full_path = dir_path / f"{base}_full_{suffix}.txt"
    with open(full_path, "w", encoding="utf-8") as f:
        f.write("\n".join(merged_content))
    return full_path

def main():
    files = list(Path("C:/翻訳/音声/今から").glob("*.mp3"))
    for file in files:
        print(f"\n>>> Processing: {file.name}")
        file_stem = file.stem
        tracker = ProgressTracker(file_stem)
        summary_memory = SummaryMemory()
        tracker.progress["summary_memory_object"] = summary_memory
        controller = AdaptiveController()
        bench = BenchmarkManager(file_stem)

        total_frames, original_sr = get_audio_info(file)
        segments = split_segments(total_frames, original_sr)

        # --- Whisper Transcription Stage ---
        stop_kobold()
        engine = WhisperEngine(WHISPER_MODEL)
        engine.load()
        
        w_history = []
        remaining_whisper_segments = [s for s in segments if tracker.get_segment_status(s[0], "whisper")["status"] != "done"]
        total_whisper_to_do = len(remaining_whisper_segments)
        
        for i, (idx, start_s, end_s) in enumerate(segments):
            segment_status = tracker.get_segment_status(idx, "whisper")
            if segment_status["status"] == "done":
                en_path = EN_DIR / f"{file_stem}_part{idx:03}_en.txt"
                if en_path.exists():
                    with open(en_path, encoding="utf-8") as f: lines = [l.strip() for l in f if l.strip()]
                    summary_memory.add_lines(lines)
                continue
            
            w_eta_sec = calculate_eta(total_whisper_to_do - len(w_history), w_history)
            t_avg = tracker.progress.get("avg_translate_time", 60.0)
            t_eta_sec = (total_whisper_to_do - len(w_history)) * t_avg
            total_eta = format_eta((w_eta_sec or 0) + t_eta_sec)
            
            temp = get_gpu_temp()
            temp_str = f"{temp}C" if temp else "N/A"
            print(f"[{i+1}/{len(segments)}] Whisper | Temp: {temp_str} | ETA: {total_eta}")
            
            item_start = time.time()
            try:
                text_res = transcribe_segment_with_engine(file, start_s, end_s, original_sr, engine)
                en_path = EN_DIR / f"{file_stem}_part{idx:03}_en.txt"
                with open(en_path, "w", encoding="utf-8") as f: f.write("\n".join(text_res))
                summary_memory.add_lines(text_res)
                tracker.update_segment_status(idx, "whisper", "done", processing_time=time.time() - item_start)
                bench.log_metrics(idx, "whisper", time.time() - item_start, controller)
            except Exception as e:
                logging.error(f"[Whisper ERROR] Segment {idx}: {e}")
                tracker.update_segment_status(idx, "whisper", "failed", last_error=str(e), processing_time=time.time() - item_start)
            
            w_history.append(time.time() - item_start)
            if idx % 3 == 0:
                gc.collect()
                torch.cuda.empty_cache()
        
        engine.unload()

        # --- Translation and Refinement Stage ---
        try:
            start_kobold()
            t_history = []
            remaining_translate_segments = [s for s in segments if tracker.get_segment_status(s[0], "translate")["status"] != "done"]
            total_translate_to_do = len(remaining_translate_segments)

            for i, (idx, _, _) in enumerate(segments):
                segment_status = tracker.get_segment_status(idx, "translate")
                if segment_status["status"] == "done": continue
                
                controller.monitor_and_adjust(tracker, bench)
                
                w_avg = tracker.progress.get("avg_whisper_time", 60.0)
                w_eta_sec = (total_translate_to_do - len(t_history)) * w_avg
                t_eta_sec = calculate_eta(total_translate_to_do - len(t_history), t_history)
                total_eta = format_eta((w_eta_sec or 0) + (t_eta_sec or 0))

                print(f"[{i+1}/{len(segments)}] Translate | ETA: {total_eta}")
                
                en_path = EN_DIR / f"{file_stem}_part{idx:03}_en.txt"
                ja_path = JA_DIR / f"{file_stem}_part{idx:03}_ja.txt"
                if not en_path.exists():
                    logging.warning(f"[Translate WARNING] English file not found for segment {idx}. Skipping translation.")
                    tracker.update_segment_status(idx, "translate", "skipped", last_error="English file not found")
                    continue
                
                with open(en_path, encoding="utf-8") as f:
                    english_lines = [l.strip() for l in f if l.strip()]
                
                t_item_start = time.time()
                try:
                    japanese_lines = process_translation_pipeline(english_lines, summary_memory, tracker, controller)
                    with open(ja_path, "w", encoding="utf-8") as f: f.write("\n".join(japanese_lines))
                    tracker.update_segment_status(idx, "translate", "done", processing_time=time.time() - t_item_start)
                    bench.log_metrics(idx, "pipeline", time.time() - t_item_start, controller)
                    controller.consecutive_success += 1
                except Exception as e:
                    logging.error(f"[Translate ERROR] Segment {idx}: {e}")
                    tracker.update_segment_status(idx, "translate", "failed", last_error=str(e), processing_time=time.time() - t_item_start)
                    controller.consecutive_success = 0
                
                t_history.append(time.time() - t_item_start)
                
                # 定期診断レポート
                elapsed_h = (time.time() - bench.start_time) / 3600
                if int(elapsed_h) in [4, 8, 11] and not getattr(bench, f"h{int(elapsed_h)}_done", False):
                    controller.print_stability_report(elapsed_h, bench)
                    setattr(bench, f"h{int(elapsed_h)}_done", True)
            
            stop_kobold()

            # --- Final Merging and Refinement ---
            print("\n>>> Finalizing and Merging...")
            merged_en_path = merge_files(file_stem, EN_DIR, "en")
            merged_ja_path = merge_files(file_stem, JA_DIR, "ja")
            
            if merged_ja_path.exists():
                with open(merged_ja_path, encoding="utf-8") as f: content = f.read()
                lines = content.splitlines()
                cleaned = stitch_incomplete_sentences(lines)
                
                final_refined_ja = []
                for chunk in batch_lines(cleaned, 100):
                    refined_result = _refine_chunk(chunk)
                    if refined_result:
                        final_refined_ja.extend(refined_result)
                    else:
                        logging.warning(f"[Final Refinement] Refinement failed for a chunk. Falling back to original chunk.")
                        final_refined_ja.extend(chunk)

                refined_path = JA_DIR / f"{file_stem}_full_ja_refined.txt"
                with open(refined_path, "w", encoding="utf-8") as f: f.write("\n".join(final_refined_ja))
            
            print(f"<<< Finished: {file.name}")
            tracker.print_final_summary()
        
        finally:
            bench.close()

if __name__ == "__main__":
    main()
