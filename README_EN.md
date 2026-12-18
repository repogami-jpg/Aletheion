<div align="center">

# Aletheion & Aletheion Setup Center

**Zero API Cost. Zero Cloud Uploads. 100% Local English-to-Japanese AI Speech-to-Text & Translation on Your NVIDIA GPU (Whisper + PLaMo-3).**

[日本語 (README.md)](README.md) | [English (README_EN.md)](README_EN.md)

[![Release](https://img.shields.io/badge/Release-v2.0.0-00d4ff?style=for-the-badge)](https://github.com/repogami-jpg/Aletheion/releases/tag/v2.0.0)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11%20(64--bit)-0078D6?style=for-the-badge&logo=windows)](https://github.com/repogami-jpg/Aletheion/releases)
[![GPU](https://img.shields.io/badge/GPU-NVIDIA%20CUDA-76B900?style=for-the-badge&logo=nvidia)](#system-requirements)
[![Privacy](https://img.shields.io/badge/Privacy-100%25%20Local%20%2F%20Offline-2ea44f?style=for-the-badge)](PRIVACY_POLICY.md)
[![Languages](https://img.shields.io/badge/Languages-133%2F133%20Verified-8b5cf6?style=for-the-badge)](docs/BENCHMARKS.md)
[![Verified Commits](https://img.shields.io/badge/Commits-SSH%20Verified-2ea44f?style=for-the-badge&logo=github)](https://github.com/repogami-jpg/Aletheion/commits/main)

[Download (v2.0.0 Releases)](https://github.com/repogami-jpg/Aletheion/releases/tag/v2.0.0) ・ [Demo Video](#demo--live-preview) ・ [Install Guide](docs/INSTALL_GUIDE_EN.md) ・ [Benchmarks](docs/BENCHMARKS.md) ・ [License](LICENSE)

</div>

---

## 🚀 What's New in v2.1.0 (133/133 Languages Verified & 4,136 Words in 54.75s)

- **133 / 133 Languages 100% Verified on Local GPU**: Complete 133-language definitions with script-specific guides and repetition guards for low-resource & multi-script languages (`VERIFIED: 133/133` on RTX 4070 Laptop 8 GB via Ollama `gemma4-e4b-kxl` / `qwen3:8b`).
- **Under-60-Second Long-Form Benchmark**: PLaMo-3-Translate-8B (`-ngl 99 -np 8 -c 8192`, 8-sentence bundling × 8x parallel) translated **4,136 words in 54.75s (4,532.6 words/min)** at 5,575 MiB VRAM and 65.02 °C GPU temperature.
- **Universal Local LLM Support & Auto-Detection**: Auto-detects running **KoboldCPP (`:5001`), llama.cpp (`:8080`), Ollama (`:11434`), and LM Studio (`:1234`)** from the GUI, with exponential-backoff retry, per-line fallback re-translation, and Japanese style unification (Auto / Plain / Polite).
- **URL Translation & Bilingual Pair Learning E2E Verified**: Confirmed clean HTML extraction, CAPTCHA/403 safety stops, domain auto-classification, and Few-Shot example recall.
- **Reliability Hardening**: OS-level file locking verified on both Windows (`msvcrt.locking`) and Linux WSL2 (`fcntl.flock`), strict RFC 8259 JSON / Unicode surrogate guards, and 100% AST mutation kill rate.
- **Cryptographic Integrity (GitHub Verified)**: Official repository updates are SSH-signed (GitHub `Verified` commits) and release packages include `SHA256SUMS.txt` checksums for tamper verification.
- **Enhanced Translation UX**: Dual 133-language dropdowns with fixed `→` indicator (`English（英語）` format), optional post-translation auto-summary (`_summary.md`) & side-by-side bilingual HTML (`_bilingual.html`), pre-run workload/ETA preview, one-click output folder launch, and clipboard instant-translate toggle.

## 🚀 What's New in v2.0.0 Live Suite (17.4x Faster)

- **PLaMo-3 Full-GPU (`-ngl 99`) + 8x Parallel + 4-Sentence Bundling**: Measured **17.4x faster** on RTX 4070 Laptop GPU (8 GB VRAM) — **0.091s/sentence**, up to **157.9 tok/s**, and **67 °C** peak GPU temperature.
- **133 Languages**: Any-to-Japanese, Japanese-to-Any, and Any-to-Any with searchable dropdowns.
- **Drag & Drop Batch Translation**: Drop `.pdf`, `.txt`, or `.srt` files directly onto the window for high-speed batch translation (or drop `.gguf` to launch the local LLM server silently).
- **Safe URL Translation**: Single-request translation for public web pages and public PDFs (automatically stops on login walls, paywalls, or CAPTCHAs).
- **Game ROI Auto-OCR, Real-Time Voice Translation (`faster-whisper large-v3-turbo`), and OBS Transparent Overlay / Shareable URL**.
- **Real-World Document Benchmark (Dec 2026)**: Completed a **253-page / 14,235-line** U.S. Congressional transcript 100% locally on an RTX 4070 Laptop GPU (8 GB) — **100.0% completion (0 untranslated lines), 99.92% EN→JA conversion rate, ~95% sampled translation accuracy, and zero thermal stops** with automatic GPU cooldown control.

👉 **[Download Aletheion v2.0.0 Live Suite](https://github.com/repogami-jpg/Aletheion/releases/tag/v2.0.0)**

---

## Demo & Live Preview

<div align="center">

![Aletheion v2.0 Live Suite Demo](docs/demo/v2_live_demo.gif)

*Place a transparent frame over any game or video. 0.1s persistent local OCR + local LLM displays natural translations in real time (with OBS transparent overlay & shareable URL).*

</div>

- **Quick Install Guide Video (40s)**: [docs/demo/install_guide_demo.mp4](docs/demo/install_guide_demo.mp4)
- **Full Walkthrough Video (~2 min / Real UI)**: [docs/demo/aletheion_demo.mp4](docs/demo/aletheion_demo.mp4)
- **Subtitles**: [English Subtitles (SRT)](docs/demo/aletheion_demo_en.srt) / [Japanese Subtitles (SRT)](docs/demo/aletheion_demo_ja.srt)

---

## What is Aletheion?

**Aletheion** is a desktop application that combines **Whisper** (speech recognition) and a **Local LLM (GGUF)** to transcribe audio/video and produce natural Japanese translations **100% locally on your own Windows PC** — with zero external API calls and zero usage fees.

The bundled **Aletheion Setup Center** eliminates complex Python/CUDA setup by providing a guided GUI for hardware scanning, compatibility checks, offline installation, model registration, automated diagnostics/recovery, atomic rollback updates, and data-preserving uninstallation.

---

## Key Features

| Feature | Description |
|---|---|
| **100% Local & Offline** | Audio, video, transcripts, and translations stay strictly on your PC. No external APIs or telemetry. |
| **Whisper × Local LLM Pipeline** | Runs Whisper transcription followed by local GGUF LLM (`llama.cpp`) translation into natural Japanese. |
| **Glossary, Learning & Speaker Context** | Keeps domain terminology, proper nouns, and speaker context consistent across long recordings. |
| **Hardware Safety Controls** | Real-time GPU/CPU temperature and VRAM monitoring prevents thermal throttling and OOM crashes. |
| **Aletheion Setup Center** | GUI installer, environment diagnostics, auto-recovery, rollback updates, and `data/`-preserving uninstall. |

---

## Screenshots (Real Application UI)

| Main Screen (Mode Setup) | Processing & GPU Monitor |
|---|---|
| ![Main Screen](docs/images/01_main_mode.png) | ![Processing & GPU Monitor](docs/images/02_processing_monitor.png) |

| Glossary & Term Management | Settings & Bilingual Learning |
|---|---|
| ![Glossary](docs/images/03_glossary_results.png) | ![Settings & Learning](docs/images/04_settings_learning.png) |

| Speaker Context |
|---|
| ![Speaker Context](docs/images/05_speaker_context.png) |

---

## Architecture & Local Pipeline

![Aletheion System Architecture](docs/images/architecture.png)

1. **Audio Input**: Normalized via **FFmpeg LGPL Shared** (`win64-lgpl-shared`, zero GPL DLLs).
2. **Transcription**: Local GPU inference with **Whisper Large-v3** (CUDA).
3. **Context & Translation**: Applies glossary, bilingual learning, and speaker context before translating via local LLM server (`llama.cpp` MIT at `127.0.0.1:5001`).
4. **Output & Persistence**: Saves results locally under `data/` with zero external network traffic.

---

## System Requirements

- **OS**: Windows 10 / 11 (64-bit)
- **GPU**: NVIDIA GPU (8GB+ VRAM recommended; NVIDIA Driver 551.61+ recommended, < 531.14 unsupported)
- **RAM / Storage**: 16GB+ RAM recommended / 20GB+ free disk space
- **Translation Direction**: **English -> Japanese only** (*Japanese -> English and other language pairs are not supported*).
- **AI Models (Distribution Mode B)**: Whisper (Large-v3) and the translation LLM (**PLaMo-3-Translate-8B** GGUF) are **not bundled**. Please supply and register your own models in accordance with their respective licenses.
  - **Important**: Aletheion's translation pipeline and reported results were built and validated **exclusively with PLaMo-3 (PLaMo-3-Translate-8B)**. Other LLM models are unverified.

---

## Installation & Usage

See the full step-by-step [Installation Guide (docs/INSTALL_GUIDE_EN.md)](docs/INSTALL_GUIDE_EN.md).

1. Download `AletheionSetupCenter_v1.3.0_x64_unsigned.zip`, the 4 payload files, and `SHA256SUMS.txt` from [Releases (v1.3.0)](https://github.com/repogami-jpg/Aletheion/releases/tag/v1.3.0), then verify checksums with `Get-FileHash -Algorithm SHA256`.
2. Extract the ZIP and launch `AletheionSetupCenter\AletheionSetupCenter.exe` (unsigned build: if SmartScreen appears, click *More info* -> *Run anyway* after verifying SHA-256).
3. Follow `HARDWARE SCAN` -> `COMPATIBILITY` -> `INSTALLATION` -> `MODEL MANAGER` -> `CONFIGURATION`.
4. Launch Aletheion from your installation directory, select your audio file, and start translation (desktop shortcuts are not auto-created in v1.3.0).

---

## Benchmarks & Verified Evidence

See [docs/BENCHMARKS.md](docs/BENCHMARKS.md) for full details.

- **Test Hardware**: Acer Predator Helios Neo 16 / Intel Core i7-14700HX / 32GB RAM / NVIDIA RTX 4070 Laptop GPU (8GB) / Windows 64-bit.
- **Developer Operational Record (Self-Reported)**: **~379 hours** of audio processed in **~90 hours**; **100% file processing completion rate** and **100% translation generation rate** (*translation accuracy and semantic fidelity are not quantitatively benchmarked; raw logs are private for data privacy*).
- **Automated Pre-Release Verification (Logged Evidence)**: **23 / 23 pytest tests PASS** (61.71s), FFmpeg LGPL real audio conversion **PASS**, GitHub Releases live download SHA-256 **5 / 5 MATCH**.
- **Explicitly Unverified / Out of Scope**: Second-PC hardware test (`BLOCKED — NO SECOND PC`), long-run integrated real-model test (`NOT RUN`), code signing (`NotSigned`).

---

## Safety Controls

- **Thermal & VRAM Protection**: Real-time GPU/CPU temperature and VRAM guards, including persistent cumulative limits (15m single / 30m cumulative / 10m cooldown) when CPU temperature is unavailable (`CPU_TEMP_UNKNOWN`).
- **Process & CUDA Isolation**: Process guard for `aletheion.exe` / `llama-server.exe` and isolated CUDA 12.1 / 12.4 runtime paths.
- **Safe Updates & Data Preservation**: Automatic rollback on failed updates; uninstaller preserves `data/` (models, dictionaries, outputs, logs) by default.

---

## FAQ & Troubleshooting

- **Q: Does Aletheion send any audio or text to external servers?**  
  A: No. All processing is 100% local and offline ([PRIVACY_POLICY.md](PRIVACY_POLICY.md)).
- **Q: Why does Windows SmartScreen show a warning?**  
  A: v1.3.0 is unsigned (`NotSigned`). Always verify `SHA256SUMS.txt` before running.
- **Q: How do I fix GPU errors or port 5001 conflicts?**  
  A: Run `DIAGNOSTICS` in Setup Center for automated checks and safe recovery, or open an issue on [GitHub Issues](https://github.com/repogami-jpg/Aletheion/issues).

---

## License

> **Important**: Aletheion's original source code and official binaries are **Source-Available, Proprietary (No-Modification)**. Modification, derivative works, unauthorized redistribution, and unauthorized commercial use are prohibited. Third-party OSS components (FFmpeg LGPLv3, `llama.cpp` MIT, PySide6 LGPLv3, etc.) remain governed by their own licenses.

- [LICENSE](LICENSE) / [EULA.md](EULA.md) / [COPYRIGHT.md](COPYRIGHT.md)
- [THIRD_PARTY_LICENSES/README.md](THIRD_PARTY_LICENSES/README.md) / [PRIVACY_POLICY.md](PRIVACY_POLICY.md) / [SECURITY.md](SECURITY.md) / [CONTRIBUTING.md](CONTRIBUTING.md)

---

If you find Aletheion useful, please consider giving it a **Star**!
