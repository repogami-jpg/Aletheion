import os
import platform
import sys
import time
import gc
import math
import logging
import subprocess
import json
import re
import random
import psutil
from pathlib import Path
from typing import List, Dict, Any, Optional
from collections import deque
from statistics import median
from contextlib import contextmanager

import torch
import numpy as np
import soundfile as sf
import torchaudio
import nltk
import requests
from tqdm import tqdm

# ============================================================================
# Tier2: Modularized Imports
# ============================================================================
from config import RUNTIME_CONFIG, BASE_DIR, EN_DIR, JA_DIR, LOG_DIR, DEVICE, DTYPE, TERM_RULES, WHISPER_MODEL
from utils.logger_utils import setup_logging, append_jsonl, log_recovery_event, log_benchmark_metric, save_audit_report
from utils.io_utils import safe_write_text
from core.progress_tracker import ProgressTracker
from core.recovery_manager import RecoveryManager
from core.whisper_engine import WhisperEngine
from core.translation_pipeline import TranslationPipeline

# ============================================================================
# Global Initialization & NLTK Setup
# ============================================================================
dst = Path(__file__).resolve()

if platform.system() != "Windows":
    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

setup_logging(LOG_DIR)

try:
    NLTK_SENT_TOKENIZER = nltk.data.load('tokenizers/punkt/english.pickle')
except Exception:
    try:
        nltk.download('punkt', quiet=True)
        NLTK_SENT_TOKENIZER = nltk.data.load('tokenizers/punkt/english.pickle')
    except Exception:
        NLTK_SENT_TOKENIZER = None

# ============================================================================
# Improved: FileProcessingContext で AUDIT_STATS をファイルごとに管理
# ============================================================================
class FileProcessingContext:
    """ファイル処理用の状態を管理するコンテキストマネージャー"""
    def __init__(self):
        self.audit_stats = {
            "timeout_distribution": {
                "NETWORK_TIMEOUT": 0, "KOBOLD_STALL": 0,
                "EMPTY_RESPONSE": 0, "INVALID_JSON": 0, "RESPONSE_MISMATCH": 0
            },
            "total_retries": 0,
            "total_recovery_count": 0,
            "recovery_success_count": 0,
            "fallback_count": 0
        }
    
    def reset(self):
        """状態をリセット"""
        for k in self.audit_stats["timeout_distribution"]:
            self.audit_stats["timeout_distribution"][k] = 0
        self.audit_stats["total_retries"] = 0
        self.audit_stats["total_recovery_count"] = 0
        self.audit_stats["recovery_success_count"] = 0
        self.audit_stats["fallback_count"] = 0

# ============================================================================
# GPU Utilities
# ============================================================================
_gpu_info_cache = {"timestamp": 0, "data": None}
GPU_INFO_CACHE_SEC = 5.0

def get_gpu_info() -> Dict[str, Any]:
    global _gpu_info_cache
    now = time.time()
    if now - _gpu_info_cache["timestamp"] < GPU_INFO_CACHE_SEC and _gpu_info_cache["data"] is not None:
        return _gpu_info_cache["data"]
    try:
        output = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=temperature.gpu,memory.used,memory.total", "--format=csv,noheader,nounits"],
            encoding="utf-8"
        )
        parts = [x.strip() for x in output.strip().split(',')]
        if len(parts) >= 3:
            temp = int(parts[0]) if parts[0] else None
            vram_used = float(parts[1]) if parts[1] else None
            vram_total = float(parts[2]) if parts[2] else None
            data = {"temp": temp, "vram_used": vram_used, "vram_total": vram_total}
            _gpu_info_cache = {"timestamp": now, "data": data}
            return data
    except Exception as e:
        logging.debug(f"[GPU INFO] nvidia-smi query failed: {e}")
    return {"temp": None, "vram_used": None, "vram_total": None}

def get_gpu_temp() -> Optional[int]:
    return get_gpu_info()["temp"]

# ============================================================================
# Audio Utilities
# ============================================================================
def get_audio_info(path: Path) -> tuple:
    info = sf.info(str(path))
    return info.frames, info.samplerate

def split_segments(total_frames: int, original_sr: int) -> List[tuple]:
    segment_sec = RUNTIME_CONFIG["audio"]["segment_sec"]
    total_sec = total_frames / original_sr
    segments = []
    for i in range(math.ceil(total_sec / segment_sec)):
        start_sec = i * segment_sec
        end_sec = min((i + 1) * segment_sec, total_sec)
        segments.append((i, start_sec, end_sec))
    return segments

# ============================================================================
# Benchmark Manager
# ============================================================================
from utils.benchmark_utils import BenchmarkManager

# ============================================================================
# KoboldCPP Lifecycle Management with Context Manager
# ============================================================================
_kobold_process = None

@contextmanager
def kobold_context():
    """KoboldCPP をコンテキストマネージャーで管理する"""
    global _kobold_process
    try:
        if start_kobold():
            yield
        else:
            raise RuntimeError("Failed to start KoboldCPP")
    finally:
        stop_kobold()

def start_kobold():
    """
    Hybrid startup: First tries Enter-key confirmation, then falls back
    to health-check polling with recommended parameters display.
    """
    health_url = RUNTIME_CONFIG["llm"]["health_endpoint"]

    # === Phase 1: Check if already running ===
    try:
        res = requests.get(health_url, timeout=2)
        if res.status_code == 200:
            print("KoboldCPP は既に起動しています。")
            return True
    except Exception:
        pass

    # === Phase 2: Enter-key wait mode ===
    print("\n" + "=" * 60)
    print("【手動起動】KoboldCPP を起動してください。")
    print("KoboldCPPのロードが完了し、APIが使えるようになったら、")
    print("↓ このターミナルで Enter キーを押してください。")
    print("=" * 60)

    try:
        input()
        # Verify after Enter key
        try:
            res = requests.get(health_url, timeout=5)
            if res.status_code == 200:
                print("✅ KoboldCPP 起動確認完了（ユーザー操作による）")
                return True
        except Exception:
            print("⚠️  Enterキーが押されましたが、KoboldCPPへの接続を確認できませんでした。")
            print("   自動ポーリングモードに移行します...")
    except KeyboardInterrupt:
        print("\n[中断] ユーザーによってキャンセルされました。")
        return False
    except EOFError:
        # Non-interactive environment (e.g., piped input), skip to polling
        pass

    # === Phase 3: Health-check polling with parameter guidance ===
    print("\n" + "=" * 60)
    print("⚠️  KoboldCPP が起動していません。")
    print(f"   以下の推奨パラメータで手動起動してください:")
    print(f"   C:\\翻訳\\KoboldCPP\\koboldcpp.exe ^")
    print(f"     --model <モデルパス> ^")
    print(f"     --port 5001 ^")
    print(f"     --gpulayers 28 ^")
    print(f"     --threads 8 ^")
    print(f"     --batchsize 256 ^")
    print(f"     --contextsize 4096")
    print(f"\n   ※ 76℃以下に収まるなら --gpulayers を30→32と段階的に上げてください。")
    print(f"   起動後、Aletheion が自動的に検知して翻訳を開始します。")
    print("=" * 60 + "\n")

    print("KoboldCPP の応答を待機中... (Ctrl+C で中断)")
    while True:
        try:
            res = requests.get(health_url, timeout=3)
            if res.status_code == 200:
                print("\n✅ KoboldCPP 起動確認完了！翻訳を開始します。")
                return True
        except KeyboardInterrupt:
            logging.warning("[User Interrupt] Translation cancelled by user.")
            return False
        except Exception:
            pass
        time.sleep(3)


def stop_kobold():
    """Stop KoboldCPP gracefully, with fallback to taskkill."""
    global _kobold_process
    print("KoboldCPP 停止中...")
    if _kobold_process:
        try:
            _kobold_process.terminate()
            _kobold_process.wait(timeout=10)
        except Exception:
            try:
                _kobold_process.kill()
            except Exception:
                pass
        _kobold_process = None
    else:
        # Fallback: kill externally started instances
        try:
            subprocess.run(["taskkill", "/F", "/IM", "koboldcpp.exe"], capture_output=True, timeout=5)
        except Exception:
            pass
    # Wait for CUDA context to actually release VRAM
    time.sleep(3)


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
    safe_write_text(full_path, "\n".join(merged_content))
    return full_path


# ============================================================================
# Improved: チャンク計算ロジックを独立した関数に
# ============================================================================
def calculate_chunk_map(file_stem: str, segments: List[tuple], config: dict) -> tuple:
    """
    セグメントごとのチャンク数を計算
    
    Returns:
        (total_chunks, chunk_map) - チャンク総数と {idx: chunk_count} の辞書
    """
    from core.translation_pipeline import batch_sentences_by_char_and_count
    
    total_chunks = 0
    chunk_map = {}

    for idx, _, _ in segments:
        en_path = EN_DIR / f"{file_stem}_part{idx:03}_en.txt"
        if not en_path.exists():
            chunk_map[idx] = 0
            continue

        with open(en_path, encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip()]

        if not lines:
            chunk_map[idx] = 0
            continue

        chunk_list = list(batch_sentences_by_char_and_count(
            lines,
            max_sentences=config["pipeline"]["batch_max_sentences"],
            max_chars=config["pipeline"]["batch_max_chars"]
        ))

        chunk_count = len(chunk_list)
        chunk_map[idx] = chunk_count
        total_chunks += chunk_count
        
        logging.debug(f"[Chunk Calc] Segment {idx}: {len(lines)} lines -> {chunk_count} chunks")

    logging.info(f"[Total Chunks] Calculated: {total_chunks} chunks across all segments")
    return total_chunks, chunk_map


# ============================================================================
# Improved: 翻訳進捗バー + ETA 計算ロジック
# ============================================================================
class TranslationProgressManager:
    """翻訳進捗を統一的に管理"""
    
    def __init__(self, total_chunks: int, is_text_mode: bool = False):
        self.total_chunks = total_chunks
        self.is_text_mode = is_text_mode
        self.segment_times = []
        self.processed_chunks = 0
        
        # tqdm 初期化
        if is_text_mode:
            self.pbar = tqdm(
                total=1,
                desc="Translate",
                unit="seg",
                position=0,
                leave=True,
                dynamic_ncols=True,
                bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}{postfix}]"
            )
        else:
            self.pbar = tqdm(
                total=total_chunks,
                desc="Translate",
                unit="chunk",
                position=0,
                leave=True,
                dynamic_ncols=True,
                bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}{postfix}]"
            )
    
    def record_segment_time(self, elapsed_sec: float):
        """セグメント処理時間を記録"""
        self.segment_times.append(elapsed_sec)
    
    def update(self, chunk_count: int):
        """進捗を更新 + ETA を計算"""
        self.processed_chunks += chunk_count
        
        # 移動平均を計算（過去5セグメント）
        recent_avg = (
            sum(self.segment_times[-5:]) / min(len(self.segment_times), 5)
            if self.segment_times else 0
        )
        
        # ETA 計算
        if self.is_text_mode:
            remaining = 1 - self.pbar.n
            eta_sec = max(0, remaining * recent_avg)
            postfix_str = f"ETA: {int(eta_sec//60):02d}:{int(eta_sec%60):02d}, Avg: {recent_avg:.1f}s"
        else:
            remaining_chunks = self.total_chunks - self.pbar.n
            eta_sec = max(0, remaining_chunks * recent_avg) if recent_avg > 0 else 0
            postfix_str = f"ETA: {int(eta_sec//60):02d}:{int(eta_sec%60):02d}, Avg: {recent_avg:.2f}s/chunk"
        
        self.pbar.set_postfix_str(postfix_str)
        self.pbar.update(chunk_count)
    
    def close(self):
        """進捗バーを閉じる"""
        self.pbar.close()


# ============================================================================
# Main Execution Loop
# ============================================================================
def main():
    # === DEBUG: Show absolute paths ===
    print("=" * 60)
    print(f"[DEBUG] BASE_DIR : {BASE_DIR.resolve()}")
    print(f"[DEBUG] EN_DIR   : {EN_DIR.resolve()}")
    print(f"[DEBUG] JA_DIR   : {JA_DIR.resolve()}")
    print(f"[DEBUG] LOG_DIR  : {LOG_DIR.resolve()}")
    print(f"[DEBUG] INPUT    : {Path(RUNTIME_CONFIG['paths']['input_audio']).resolve()}")
    print("=" * 60)

    input_dir = Path(RUNTIME_CONFIG["paths"]["input_audio"])
    files = list(input_dir.glob("*.mp3"))

    for file in files:
        # === Create context for this file ===
        file_context = FileProcessingContext()
        file_context.reset()

        print(f"\n>>> Processing: {file.name}")
        file_stem = file.stem

        tracker = ProgressTracker(file_stem, LOG_DIR)

        recovery = RecoveryManager(
            config=RUNTIME_CONFIG,
            progress_tracker=tracker,
            logger_utils=None,
            gpu_monitor=sys.modules[__name__],
            log_dir=LOG_DIR
        )

        pipeline = TranslationPipeline(
            recovery=recovery,
            audit_stats=file_context.audit_stats
        )

        bench = BenchmarkManager(file_stem)
        summary_memory = tracker.get_summary_memory()

        total_frames, original_sr = get_audio_info(file)
        segments = split_segments(total_frames, original_sr)

        # Whisper 前に Kobold を止める
        stop_kobold()

        # Whisper ロード
        engine = WhisperEngine(model_name=WHISPER_MODEL, recovery=recovery)
        engine.load()

        # =========================
        # Whisper フェーズ
        # =========================
        for i, (idx, start_s, end_s) in enumerate(segments):
            en_path = EN_DIR / f"{file_stem}_part{idx:03}_en.txt"
            print(f"[DEBUG] Segment {idx} Check: Exists={en_path.exists()} | Path={en_path.resolve()}")

            segment_status = tracker.get_segment_status(idx, "whisper")

            if segment_status["status"] == "done" and en_path.exists():
                with open(en_path, encoding="utf-8") as f:
                    lines = [l.strip() for l in f if l.strip()]
                summary_memory.add_lines(lines)
                continue
            elif segment_status["status"] == "done" and not en_path.exists():
                logging.warning(f"[Ghost State Detected] Whisper Segment {idx} marked as done but file missing. Forcing re-run.")
                tracker.update_segment_status(idx, "whisper", "pending")

            temp = get_gpu_temp()
            temp_str = f"{temp}C" if temp else "N/A"
            print(f"[{i+1}/{len(segments)}] Whisper | Temp: {temp_str}")

            item_start = time.time()
            try:
                text_res = engine.transcribe_segment(file, start_s, end_s, original_sr)
                safe_write_text(en_path, "\n".join(text_res))
                summary_memory.add_lines(text_res)
                elapsed_whisper = time.time() - item_start

                tracker.update_segment_status(idx, "whisper", "done", processing_time=elapsed_whisper)
                tracker.update_avg_whisper_time(elapsed_whisper)

                bench.log_metrics(idx, "whisper", elapsed_whisper, recovery)
                recovery.record_post_recovery_latency(bench, "whisper", elapsed_whisper)
            except Exception as e:
                logging.error(f"[Whisper ERROR] Segment {idx}: {e}")
                tracker.update_segment_status(
                    idx, "whisper", "failed",
                    last_error=str(e),
                    processing_time=time.time() - item_start
                )

            recovery.check_and_recover(bench)
            recovery.gpu_throttle()

        engine.unload()

        # Post-Whisper VRAM Stabilization
        torch.cuda.empty_cache()
        torch.cuda.synchronize()
        stop_kobold()
        gc.collect()
        time.sleep(1.0)

        whisper_unload_vram = get_gpu_info()["vram_used"]
        logging.info(f"[Whisper Unload Complete] VRAM after unload: {whisper_unload_vram:.0f}MB")
        if whisper_unload_vram and whisper_unload_vram > 2000:
            logging.warning(f"[Whisper Unload WARNING] VRAM {whisper_unload_vram:.0f}MB still used. Emergency cooling.")
            recovery.safe_empty_cache()
            gc.collect()
            time.sleep(2.0)

        # =========================
        # 翻訳フェーズ（Kobold）
        # =========================
        # チャンク数の計算（翻訳フェーズ前に1度だけ）
        is_text_mode = False
        total_chunks, chunk_map = calculate_chunk_map(file_stem, segments, RUNTIME_CONFIG)
        
        logging.info(f"[Translation Phase] Total chunks: {total_chunks}, is_text_mode: {is_text_mode}")
        logging.info(f"[Chunk Map] {chunk_map}")

        # 翻訳進捗マネージャーを初期化
        progress_mgr = TranslationProgressManager(total_chunks, is_text_mode)

        with kobold_context():
            trans_start_vram = get_gpu_info()["vram_used"]
            logging.info(f"[Translation Start] VRAM before translation: {trans_start_vram:.0f}MB")
            if trans_start_vram and trans_start_vram > 6500:
                logging.error(f"[Translation Pre-check] VRAM {trans_start_vram:.0f}MB too high. Force cooling.")
                recovery.safe_empty_cache()
                gc.collect()
                time.sleep(5.0)

            # ---------------------------------------------------------
            # 翻訳ループ
            # ---------------------------------------------------------
            for i, (idx, _, _) in enumerate(segments):
                en_path = EN_DIR / f"{file_stem}_part{idx:03}_en.txt"
                ja_path = JA_DIR / f"{file_stem}_part{idx:03}_ja.txt"

                segment_status = tracker.get_segment_status(idx, "translate")
                is_done = segment_status["status"] == "done"

                if is_done and (not ja_path.exists() or ja_path.stat().st_size == 0):
                    logging.warning(f"[Ghost State] Translate Segment {idx} done but file missing/empty. Re-run.")
                    tracker.update_segment_status(idx, "translate", "pending")
                    is_done = False

                if is_done and ja_path.exists() and ja_path.stat().st_size > 1024:
                    # 進捗バー更新
                    progress_mgr.update(chunk_map.get(idx, 0))
                    continue

                if not en_path.exists():
                    tracker.update_segment_status(idx, "translate", "skipped", last_error="English file not found")
                    progress_mgr.update(chunk_map.get(idx, 0))
                    continue

                with open(en_path, encoding="utf-8") as f:
                    english_lines = [l.strip() for l in f if l.strip()]

                t_item_start = time.time()
                try:
                    japanese_lines = pipeline.process(
                        english_lines,
                        summary_memory,
                        speaker_type="congress_member"
                    )

                    is_failed = any("[翻訳失敗]" in line for line in japanese_lines)

                    safe_write_text(ja_path, "\n".join(japanese_lines))

                    elapsed_segment = time.time() - t_item_start
                    progress_mgr.record_segment_time(elapsed_segment)

                    if is_failed:
                        file_context.audit_stats["fallback_count"] += 1
                        tracker.update_segment_status(
                            idx, "translate", "failed",
                            last_error="Fallback tag detected",
                            processing_time=elapsed_segment
                        )
                    else:
                        tracker.update_segment_status(
                            idx, "translate", "done",
                            processing_time=elapsed_segment
                        )
                        tracker.update_avg_translate_time(elapsed_segment)

                except Exception as e:
                    elapsed_segment = time.time() - t_item_start
                    progress_mgr.record_segment_time(elapsed_segment)
                    logging.error(f"[Translate ERROR] Segment {idx}: {e}")
                    tracker.update_segment_status(
                        idx, "translate", "failed",
                        last_error=str(e),
                        processing_time=elapsed_segment
                    )

                # 進捗バー更新
                progress_mgr.update(chunk_map.get(idx, 0))
                
                recovery.check_and_recover(bench)
                recovery.gpu_throttle()

        progress_mgr.close()

        recovery.safe_empty_cache()
        gc.collect()
        time.sleep(0.5)

        elapsed_h = (time.time() - bench.start_time) / 3600
        if int(elapsed_h) in [4, 8, 11] and not getattr(bench, f"h{int(elapsed_h)}_done", False):
            recovery.print_stability_report(elapsed_h, bench)
            setattr(bench, f"h{int(elapsed_h)}_done", True)

        print("\n>>> Finalizing and Merging...")
        merged_en_path = merge_files(file_stem, EN_DIR, "en")
        merged_ja_path = merge_files(file_stem, JA_DIR, "ja")

        if merged_ja_path.exists():
            with open(merged_ja_path, encoding="utf-8") as f:
                content = f.read()
            lines = content.splitlines()

            from core.whisper_engine import stitch_incomplete_sentences
            from core.translation_pipeline import batch_sentences_by_char_and_count

            cleaned = stitch_incomplete_sentences(lines)
            final_refined_ja = []
            max_chars = RUNTIME_CONFIG["pipeline"].get("refine_batch_chars", 4000)
            for chunk in batch_sentences_by_char_and_count(cleaned, max_sentences=100, max_chars=max_chars):
                final_refined_ja.extend(chunk)

            refined_path = JA_DIR / f"{file_stem}_full_ja_refined.txt"
            safe_write_text(refined_path, "\n".join(final_refined_ja))

        bench.generate_audit_report(file_stem)
        bench.close()
        print(f"<<< Finished: {file.name}")


if __name__ == "__main__":
    main()
