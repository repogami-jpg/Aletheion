<div align="center">

# Aletheion & Aletheion Setup Center

**あなたの NVIDIA GPU で完結する、ローカル AI 音声文字起こし＆日本語翻訳システム**  
**Local AI transcription and Japanese translation powered by your NVIDIA GPU**

[![Release](https://img.shields.io/badge/Release-v1.3.0-00d4ff?style=for-the-badge)](https://github.com/repogami-jpg/Aletheion/releases/tag/v1.3.0)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11%20(64--bit)-0078D6?style=for-the-badge&logo=windows)](#システム要件--system-requirements)
[![GPU](https://img.shields.io/badge/GPU-NVIDIA%20CUDA-76B900?style=for-the-badge&logo=nvidia)](#システム要件--system-requirements)
[![Privacy](https://img.shields.io/badge/Privacy-100%25%20Local-2ea44f?style=for-the-badge)](PRIVACY_POLICY.md)

[ダウンロード / Download](https://github.com/repogami-jpg/Aletheion/releases/tag/v1.3.0) · [クイックスタート / Quick Start](#クイックスタート--quick-start) · [既知の制約 / Limitations](#検証範囲と既知の制約--verification-and-limitations)

</div>

---

## 概要 / Overview

Aletheion は、Whisper による音声認識と、ローカル GGUF モデルによる文脈翻訳を組み合わせ、音声・動画から日本語への文字起こしと翻訳を PC 内で処理する Windows 用アプリケーションです。

Aletheion combines Whisper-based speech recognition with a local GGUF language model to transcribe and translate audio or video into Japanese, entirely on a Windows PC.

### 解決する課題 / Problems it solves

- 長時間の音声をクラウド API へ送ることなく処理したい  
  Process long recordings without sending them to a cloud API.
- 機密や個人的な音声を外部サーバーにアップロードしたくない  
  Keep confidential or personal audio off external servers.
- 従量課金を気にせず、手元の NVIDIA GPU を活用したい  
  Use a local NVIDIA GPU without per-use API charges.
- Python・CUDA・依存関係の構築を手作業で行いたくない  
  Avoid manually assembling Python, CUDA, and runtime dependencies.

> 処理内容はアプリ内で完結します。ただし、初回ダウンロードやモデル入手など、インターネット接続を必要とする操作は別です。  
> Processing stays on your PC. Downloads and model acquisition may require an internet connection.

---

## 主な機能 / Features

| 日本語 | English |
|---|---|
| **ローカル処理** — 音声・動画・文字起こし・翻訳結果を PC 内で処理 | **Local processing** — Audio, video, transcripts, and translations remain on the PC |
| **Whisper × GGUF 翻訳** — 音声認識と文脈を考慮した日本語翻訳を連携 | **Whisper × GGUF translation** — Speech recognition paired with context-aware Japanese translation |
| **用語辞書・対訳学習・話者文脈** — 固有名詞や専門用語を管理 | **Terminology and speaker context** — Manage proper nouns, technical terms, and bilingual reference data |
| **GPU / CPU 状態監視** — 温度、VRAM、メモリ使用量を確認 | **GPU / CPU monitoring** — Monitor temperature, VRAM, and memory usage |
| **Setup Center** — ハードウェア診断、オフライン展開、モデル登録、修復、更新 | **Setup Center** — Hardware checks, offline deployment, model registration, repair, and updates |
| **安全なアンインストール** — 利用者データの保持と選択が可能 | **Data-preserving uninstall** — Optionally keep user data while removing the application |

---

## 想定ユーザー / Use cases

- 英語講義、技術動画、Podcast、配信アーカイブを日本語化したい方  
  Japanese-language use for lectures, tutorials, podcasts, and archived streams.
- 機密・個人情報をクラウドへ送らず文字起こしと翻訳を行いたい方  
  Transcription and translation without uploading private or confidential data.
- NVIDIA GPU を使い、API 課金のないローカル環境を構築したい方  
  Local GPU processing without metered API usage.
- Python・CUDA の競合や依存関係エラーを避けたい方  
  A packaged setup intended to reduce manual Python and CUDA dependency work.

---

## システム要件 / System requirements

- **OS**: Windows 10 / 11（64-bit） / 64-bit Windows 10 or 11
- **GPU**: NVIDIA GPU、VRAM 8 GB 以上推奨 / NVIDIA GPU; 8 GB+ VRAM recommended
- **Driver**: NVIDIA ドライバ 551.61 以上推奨。531.14 未満は非対応  
  Driver 551.61+ recommended; versions below 531.14 are unsupported.
- **Memory**: RAM 16 GB 以上推奨 / 16 GB+ RAM recommended
- **Storage**: 空き容量 20 GB 以上推奨 / 20 GB+ free disk space recommended
- **Models**: Whisper モデルと翻訳 GGUF モデルは同梱されません。利用者がライセンスを確認の上で用意してください。  
  Whisper and translation GGUF models are not bundled. Obtain models separately and follow each provider's terms.

**推奨スペック例 / Example:** RTX 4070 Laptop、8 GB VRAM、Windows 11 64-bit  
**最低保証ではありません。実際の速度と対応規模はモデルやハードウェアに依存します。**  
This is not a minimum-guarantee specification. Performance depends on the selected models and hardware.

---

## クイックスタート / Quick Start

### 1. リリースをダウンロード / Download the release

[Releases — v1.3.0](https://github.com/repogami-jpg/Aletheion/releases/tag/v1.3.0) から次のファイルを取得します。

Download the following files:

- `AletheionSetupCenter_v1.3.0_x64_unsigned.zip`
- `app.zip`
- `runtime_llama_mit.zip`
- `runtime_ffmpeg_lgpl.zip`
- `manifest.sha256.json`
- `SHA256SUMS.txt`

### 2. ファイルを検証 / Verify the files

各ファイルの SHA-256 を照合し、`SHA256SUMS.txt` に記載された値と一致することを確認してください。

Verify the downloaded files against `SHA256SUMS.txt`:

```powershell
Get-FileHash -Algorithm SHA256 .\AletheionSetupCenter_v1.3.0_x64_unsigned.zip
Get-FileHash -Algorithm SHA256 .\app.zip
Get-FileHash -Algorithm SHA256 .\runtime_llama_mit.zip
Get-FileHash -Algorithm SHA256 .\runtime_ffmpeg_lgpl.zip
Get-FileHash -Algorithm SHA256 .\manifest.sha256.json
```

### 3. Setup Center を起動 / Start Setup Center

1. ZIP を任意のフォルダに展開します。  
   Extract the ZIP to a folder of your choice.
2. 展開されたフォルダ内の `AletheionSetupCenter.exe` を起動します。  
   Run `AletheionSetupCenter.exe` from the extracted folder.
3. SmartScreen に警告が表示された場合は、SHA-256 を確認した上で「詳細情報」→「実行」を選択できます。  
   If SmartScreen warns about the unsigned build, use **More info → Run** only after verifying the SHA-256.

このビルドはコード署名されていません。 / This build is not code-signed.

### 4. インストール / Install

Setup Center で次の順序で進めます。

Follow these screens in Setup Center:

1. `HARDWARE SCAN`
2. `COMPATIBILITY`
3. `INSTALLATION`

展開先フォルダを指定し、`app.zip`、Llama Runtime、FFmpeg Runtime、マニフェストを配置したペイロードフォルダを選択します。

Select an installation folder and the payload folder containing `app.zip`, the Llama and FFmpeg runtimes, and `manifest.sha256.json`.

### 5. モデルを登録 / Register models

`MODEL MANAGER` から Whisper モデルと GGUF 翻訳モデルを登録し、`CONFIGURATION` で設定を確認・承認します。

Register your Whisper and GGUF models in `MODEL MANAGER`, then review and approve the settings in `CONFIGURATION`.

### 6. 起動 / Launch

インストール先フォルダ内のアプリケーション起動ファイルを実行します。デスクトップ・スタートメニューショートカットは本バージョンで自動作成されません。設定、診断、更新では Setup Center を直接起動します。

Launch the application executable from the installation folder. Desktop and Start menu shortcuts are not created automatically in this release. Use `AletheionSetupCenter.exe` for Setup Center operations.

---

## アンインストールとトラブルシューティング / Uninstall and troubleshooting

- **アンインストール / Uninstall**: Setup Center の `UPDATE CENTER` から実行できます。既定では `data/` 内のモデル、辞書、翻訳データ、設定、ログを保持できます。  
  Run it from `UPDATE CENTER`. By default, user data under `data/`—models, dictionaries, translation data, settings, and logs—can be preserved.
- **診断 / Diagnostics**: `DIAGNOSTICS` で GPU、Runtime、モデル、ポート 5001、ディスク容量を確認し、修復可能な項目を安全に修復できます。  
  Check GPU detection, runtimes, models, port 5001, and disk capacity, then apply supported repairs safely.
- **ポート競合 / Port conflicts**: ポート 5001 を使用中のプロセスがないか確認してください。  
  Check for processes already using port 5001.
- **SmartScreen / unsigned build**: Microsoft SmartScreen の警告は未署名ビルドによるものです。ダウンロード元と SHA-256 を確認してください。  
  Review the download source and hash before running.

詳細な手順はリリースノートを参照してください。  
See the release notes for detailed instructions: [RELEASE_NOTES_v1.3.0.md](RELEASE_NOTES_v1.3.0.md)

---

## 検証範囲と既知の制約 / Verification and limitations

- **検証済み / Verified**: 開発者実機（Windows 64-bit / NVIDIA RTX 4070 Laptop 8 GB）でのインストール、起動、FFmpeg による実音声変換、更新ロールバック、アンインストール。  
  Developer hardware: Windows 64-bit with an NVIDIA RTX 4070 Laptop 8 GB. Installation, launch, real-audio conversion via FFmpeg, update rollback, and uninstall were tested.
- **未実施 / Not tested**: 別 PC での実機検証、実モデルを使った長時間統合翻訳テスト。  
  Multi-PC hardware testing and long-duration integrated translation testing with real models were not performed.
- **未対応 / Outside scope**: コード署名、Microsoft Store 配布（MSIX）。  
  Code signing and Microsoft Store/MSIX distribution are not included.
- **モデル未同梱 / Models not bundled**: Whisper モデルと GGUF モデルは利用者自身で用意する必要があります。  
  Users must provide their own Whisper and GGUF models.

検証状況はリリースごとに異なる場合があります。最新の内容はリリースノートを確認してください。  
Validation status may change between releases. Check the latest release notes.

---

## ライセンスと関連文書 / License and documents

Aletheion 独自のソースコードと公式バイナリは、ソース閲覧可能・改変禁止のプロプライエタリ配布です。改変、派生物の作成、無断再配布は禁止されています。

Aletheion's proprietary source code and official binaries permit source review but prohibit modification, derivative works, and redistribution.

- [LICENSE](LICENSE)
- [EULA.md](EULA.md)
- [COPYRIGHT.md](COPYRIGHT.md)
- [PRIVACY_POLICY.md](PRIVACY_POLICY.md)
- [SECURITY.md](SECURITY.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [THIRD_PARTY_LICENSES/README.md](THIRD_PARTY_LICENSES/README.md)
- [RELEASE_NOTES_v1.3.0.md](RELEASE_NOTES_v1.3.0.md)

第三者コンポーネントには、それぞれのライセンスが適用されます。 / Third-party components remain subject to their respective licenses.

---

<div align="center">

Aletheion が役立った場合は、右上の **Star** を付けて支援してください。  
If Aletheion is useful, please consider starring the repository.

問題報告や改善案は [Issues](https://github.com/repogami-jpg/Aletheion/issues) へお願いします。  
For bugs and feature requests, please use [Issues](https://github.com/repogami-jpg/Aletheion/issues).

</div>
