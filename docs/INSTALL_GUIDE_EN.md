# Aletheion Installation & User Guide

Step-by-step guide for first-time users of Aletheion & Aletheion Setup Center.

---

## 1. Download & Verification

1. Open [GitHub Releases (v1.3.0)](https://github.com/repogami-jpg/Aletheion/releases/tag/v1.3.0).
2. Download all **6 files**:
   - `AletheionSetupCenter_v1.3.0_x64_unsigned.zip`
   - `app.zip`
   - `runtime_llama_mit.zip`
   - `runtime_ffmpeg_lgpl.zip`
   - `manifest.sha256.json`
   - `SHA256SUMS.txt`
3. Verify the SHA-256 checksum in PowerShell:
   ```powershell
   Get-FileHash -Algorithm SHA256 .\AletheionSetupCenter_v1.3.0_x64_unsigned.zip
   ```
   Confirm the output matches `SHA256SUMS.txt`.

---

## 2. Installation & First Launch

1. Extract `AletheionSetupCenter_v1.3.0_x64_unsigned.zip` to any folder.
2. Place the 4 payload files (`app.zip`, `runtime_llama_mit.zip`, `runtime_ffmpeg_lgpl.zip`, `manifest.sha256.json`) into a single folder (e.g. `payloads\`).
3. Open the extracted `AletheionSetupCenter` folder and double-click **`AletheionSetupCenter.exe`**.
   - **Windows SmartScreen Warning**: Because this release is unsigned (`NotSigned`), SmartScreen may warn you. After verifying SHA-256, click **More info** -> **Run anyway**.
4. Follow the Setup Center screens:
   - **HARDWARE SCAN**: Checks GPU, VRAM, RAM, and disk space.
   - **COMPATIBILITY**: Evaluates environment readiness.
   - **INSTALLATION**: Select the `payloads\` folder and your destination directory for offline deployment.
   - **MODEL MANAGER**: Register your own Whisper and local LLM (GGUF) models (Distribution Mode B).
   - **CONFIGURATION**: Review and approve thermal/VRAM safety limits.

---

## 3. Running Audio Transcription & Translation

1. Launch Aletheion from your installation directory (desktop shortcuts are not auto-created in v1.3.0; you can create one manually via Right-Click -> Create shortcut).
2. In the **Mode / Main** tab, select the audio/video file(s) you want to process.
3. Optionally configure **Term Dictionary**, **Bilingual Learning**, and **Speaker Context**.
4. Click **Start** to run local Whisper transcription followed by local LLM translation.
5. Monitor GPU temperature, VRAM usage, and progress in the **Monitor** tab.
6. Check the generated translation output files in your configured output directory / `data/`.

---

## 4. Troubleshooting

| Issue | Resolution |
|---|---|
| **Blocked by SmartScreen** | Verify checksum against `SHA256SUMS.txt`, then click *More info* -> *Run anyway*. |
| **GPU not detected / CUDA error** | Update NVIDIA Driver to 551.61+ and run `DIAGNOSTICS` in Setup Center. |
| **Port 5001 already in use** | Stop other local LLM servers and use `DIAGNOSTICS` auto-recovery. |
| **Stopped by thermal/VRAM guard** | Check PC cooling or switch to a lighter quantized GGUF model (e.g. `Q4_K_M`). |
| **Other issues** | Report via [GitHub Issues](https://github.com/repogami-jpg/Aletheion/issues) with OS, GPU, and error details. |
