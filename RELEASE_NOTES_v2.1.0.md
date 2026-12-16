# Aletheion v2.1.0 Release Notes (2026-12-16)

## Highlights
- **133 / 133 Languages 100% Verified**: Completed full 133-language definitions and verified all 133 languages on local GPU (RTX 4070 Laptop 8 GB via Ollama `gemma4-e4b-kxl` / `qwen3:8b`, `VERIFIED: 133/133`, `FAILED: 0`).
- **4,136 Words in 54.75s (4,532.6 words/min)**: PLaMo-3-Translate-8B (`-ngl 99 -np 8 -c 8192`, 8-sentence bundling × 8x parallel) completed under 60 seconds at 5,575 MiB VRAM and 65.02 °C GPU temperature.
- **Universal Local LLM Auto-Detection**: Supports KoboldCPP (`:5001`), llama.cpp (`:8080`), Ollama (`:11434`), and LM Studio (`:1234`) with one-click GUI auto-detection, exponential-backoff retry, per-line fallback re-translation, and Japanese style unification (Auto / Plain / Polite).
- **URL Translation & Bilingual Pair Learning E2E Verified**: Confirmed clean HTML extraction, CAPTCHA/403 safety stops, domain auto-classification, and Few-Shot recall.
- **Cross-Platform Integrity Hardening**: Verified OS-level file locking on both Windows (`msvcrt.locking`) and Linux WSL2 (`fcntl.flock`), strict RFC 8259 JSON / Unicode surrogate guards, and 100% AST mutation kill rate.

## SHA-256 Verification
ダウンロードした配布ファイルの整合性は、以下のコマンドで `SHA256SUMS.txt` と照合できます。

```powershell
Get-FileHash <ダウンロードしたファイル名> -Algorithm SHA256
```
