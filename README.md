<div align="center">

# Aletheion & Aletheion Setup Center

**あなたの NVIDIA GPU で完結する、ローカル AI 音声文字起こし＆日本語翻訳システム**  
**Local AI transcription and Japanese translation powered by your NVIDIA GPU**

[日本語 (README.md)](README.md) | [English (README_EN.md)](README_EN.md)

[![Release](https://img.shields.io/badge/Release-v2.0.0-00d4ff?style=for-the-badge)](https://github.com/repogami-jpg/Aletheion/releases/tag/v2.0.0)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11%20(64--bit)-0078D6?style=for-the-badge&logo=windows)](https://github.com/repogami-jpg/Aletheion/releases)
[![GPU](https://img.shields.io/badge/GPU-NVIDIA%20CUDA-76B900?style=for-the-badge&logo=nvidia)](#必要動作環境)
[![Privacy](https://img.shields.io/badge/Privacy-100%25%20Local%20%2F%20Offline-2ea44f?style=for-the-badge)](PRIVACY_POLICY.md)
[![Languages](https://img.shields.io/badge/Languages-133%2F133%20Verified-8b5cf6?style=for-the-badge)](docs/BENCHMARKS.md)
[![Verified Commits](https://img.shields.io/badge/Commits-SSH%20Verified-2ea44f?style=for-the-badge&logo=github)](https://github.com/repogami-jpg/Aletheion/commits/main)

[ダウンロード (v2.0.0 Releases)](https://github.com/repogami-jpg/Aletheion/releases/tag/v2.0.0) ・ [デモ動画](#デモ動画動作イメージ) ・ [導入ガイド](docs/INSTALL_GUIDE.md) ・ [性能実績](docs/BENCHMARKS.md) ・ [ライセンス](LICENSE)

</div>

---

## 🚀 v2.1.0 最新アップデート（133/133 言語 100% 実機検証・4,136 語 54.75 秒）

- **133 / 133 言語 100% 実機検証完了（VERIFIED 133/133）**：全 133 言語の定義を完備し、低リソース・複文字体系言語向けの文字体系ガイド＆反復防止を導入（RTX 4070 Laptop 8GB + Ollama `gemma4-e4b-kxl` / `qwen3:8b` で全 133 言語実機合格）。
- **長文高速翻訳 60 秒切り達成**：PLaMo-3-Translate-8B（`-ngl 99 -np 8 -c 8192`・8 文まとめ送り × 8 並列）にて **4,136 語を 54.75 秒（4,532.6 語/分）**・VRAM 5,575 MiB・GPU 65.02 ℃ を実測達成。
- **ローカル LLM 汎用対応＆GUI 自動検出**：PLaMo-3 に加え **KoboldCPP (`:5001`) / llama.cpp (`:8080`) / Ollama (`:11434`) / LM Studio (`:1234`)** の自動検出ボタン、通信エラー時の自動リトライ＆失敗行のみ自動再翻訳、文体統一（自動 / 常体 / 敬体）に対応。
- **URL 翻訳＆対訳学習 E2E 検証 PASS**：HTML 本文抽出・CAPTCHA/403 安全停止・対訳ファイル読込＆自動分類＆Few-Shot お手本引き出しを実測確認。
- **耐障害性・品質保証**：OS レベル排他ロック（Windows `msvcrt.locking` / Linux WSL2 `fcntl.flock` 実測）、孤立サロゲート・NaN/Inf・境界値ガード、本番無改変 AST 実変異テスト 100% KILLED。
- **改ざん防止・署名検証（GitHub Verified）**：すべての公式更新コミットに SSH 電子署名（GitHub `Verified`）を付与し、配布パッケージは `SHA256SUMS.txt` による整合性検証に対応。
- **通常版 UX 強化**：`→` 固定・`English（英語）` 形式の 133 言語任意ペア選択プルダウン、翻訳完了時の自動要約（`_summary.md`）＆対訳 HTML（`_bilingual.html`）同時生成、翻訳前の推定所要時間プレビュー、出力フォルダワンクリック起動、クリップボード即翻訳に対応。

## 🚀 v2.0.0 Live Suite ハイライト（実測 17.4 倍速）

- **PLaMo-3 全層 GPU (`-ngl 99`) ＋ 8 並列 ＋ 4 文まとめ送り**：RTX 4070 Laptop GPU (VRAM 8GB) にて、従来設定比 **17.4 倍速**（1 文あたり **0.091 秒** / 最大 157.9 tok/s / GPU 温度 67 ℃）を実測達成。
- **133 言語対応**：多言語→日本語 / 日本語→多言語 / 任意言語→任意言語（検索付きプルダウン）。
- **ドラッグ＆ドロップ（D&D）爆速一括翻訳**：`.pdf` / `.txt` / `.srt` をウィンドウに落とすだけで一括翻訳・自動保存（`.gguf` ドロップで黒い画面なしエコ最速起動）。
- **🌐 URL 翻訳（安全ガード付き）**：公開 Web ページ・公開 PDF を単発取得してローカル翻訳（認証・課金壁・CAPTCHA は回避せず自動停止）。
- **ゲーム枠（ROI）自動 OCR 翻訳 ＆ リアルタイム音声翻訳（`faster-whisper large-v3-turbo`）＆ OBS 透過字幕 / 外部共有 URL**。
- **実文書完走実績（2026-12 実測）**：米国議会公式証言文書（**253 ページ / 14,235 行**）を RTX 4070 Laptop GPU (8GB) のみで 100% ローカル完走 — **完了率 100.0%（未翻訳 0 行）・英文→日本語変換率 99.92%・抜き打ち実用精度 約 95%・自動クールダウン制御により熱停止ゼロ**。

👉 **[Aletheion v2.0.0 Live Suite をダウンロード](https://github.com/repogami-jpg/Aletheion/releases/tag/v2.0.0)**

---

## デモ動画・動作イメージ

<div align="center">

![Aletheion v2.0 Live Suite Demo](docs/demo/v2_live_demo.gif)

*海外ゲームの画面に透過枠を重ねるだけ。0.1 秒常駐 OCR ＋ ローカル LLM で自然な日本語訳を自動表示（OBS 背景透過字幕・外部共有 URL 対応）*

<br/>

### 🖥️ Aletheion 本体 実画面ウォークスルー（全 6 タブ自動切替）

![Aletheion Real GUI Demo](docs/aletheion_real_demo.gif)

*モード・LLM設定 / 対訳学習・詳細設定 / GPU・進捗監視 / 用語辞書DB / 話者別文脈 / URL 翻訳 の全 6 タブを実機キャプチャ*

</div>

- **インストール〜起動手順動画（40 秒 / 日本語音声付き）**：[docs/demo/install_guide_demo.mp4](docs/demo/install_guide_demo.mp4)
- **全体紹介動画（約 2 分 / 実画面ウォークスルー）**：[docs/demo/aletheion_demo.mp4](docs/demo/aletheion_demo.mp4)
- **字幕ファイル**：[日本語字幕 (SRT)](docs/demo/aletheion_demo_ja.srt) / [English Subtitles (SRT)](docs/demo/aletheion_demo_en.srt)

---

## Aletheion とは何か

**Aletheion** は、Whisper（音声認識）とローカル LLM（GGUF モデル）を連携させ、**音声・動画の文字起こしから自然な日本語翻訳までを 100% 自分の PC 内だけで完結**させるデスクトップアプリケーションです。外部翻訳 API への送信や従量課金は一切発生しません。

付属の **Aletheion Setup Center** により、Python や CUDA の複雑な環境構築なしで、ハードウェア診断・適合判定・オフライン導入・モデル登録・異常修復・安全ロールバック更新・データ保全アンインストールまで GUI で安全に完結できます。

---

## 主な機能

| 日本語 | English |
|---|---|
| **100% ローカル処理・完全オフライン** | 音声・動画・文字起こし・翻訳結果はすべて PC 内で完結。外部 API 送信なし・API 課金なし。 |
| **Whisper × ローカル LLM 翻訳** | Whisper による高精度文字起こしと、手元の GGUF モデル（`llama.cpp`）による文脈を踏まえた日本語翻訳を連続実行。 |
| **用語辞書・対訳学習・話者文脈** | 専門用語・固有名詞・話者ごとの文脈を管理し、長時間音声やシリーズ作品でも表記ゆれを抑制。 |
| **ハードウェア安全制御** | GPU/CPU 温度・VRAM 使用量をリアルタイム監視し、熱暴走やメモリ不足を防止。 |
| **Aletheion Setup Center** | 環境診断・オフライン展開・モデル管理（B 方式）・自動修復・安全更新・`data/` 保全アンインストールを GUI で提供。 |

---

## スクリーンショット（実画面）

| メイン画面（モード設定） | 音声処理・GPU 監視画面 |
|---|---|
| ![メイン画面](docs/images/01_main_mode.png) | ![処理・GPU監視画面](docs/images/02_processing_monitor.png) |

| 用語辞書・翻訳品質管理画面 | 設定・対訳学習画面 |
|---|---|
| ![用語辞書画面](docs/images/03_glossary_results.png) | ![設定・対訳学習画面](docs/images/04_settings_learning.png) |

| 話者文脈画面 |
|---|
| ![話者文脈画面](docs/images/05_speaker_context.png) |

---

## 技術構成とローカル処理の仕組み

![Aletheion System Architecture](docs/images/architecture.png)

1. **音声入力＆正規化**：ローカル音声・動画ファイルを **FFmpeg LGPL 共有ビルド**（`win64-lgpl-shared`, GPL DLL 0 件）で処理。
2. **音声文字起こし**：ローカル GPU（CUDA）上で **Whisper Large-v3** により文字起こしを実行。
3. **文脈構築＆ローカル翻訳**：用語辞書・対訳学習・話者文脈を反映し、ローカル LLM サーバー（`llama.cpp` MIT / `127.0.0.1:5001`）で日本語へ翻訳。
4. **ファイル出力＆データ保全**：結果をローカルフォルダ（`data/`）へ出力。外部通信は一切行いません。

---

## 必要動作環境

- **OS**：Windows 10 / 11 (64-bit)
- **GPU**：NVIDIA GPU（VRAM 8GB 以上推奨 / NVIDIA ドライバ 551.61+ 推奨、531.14 未満非対応）
- **RAM / 空き容量**：RAM 16GB 以上推奨 / 空きストレージ 20GB 以上
- **対応翻訳方向**：**英語 → 日本語（専用）**（※日本語 → 英語および他言語翻訳は非対応）
- **AI モデル（B 方式）**：Whisper モデル（Large-v3）および翻訳 LLM（**PLaMo-3-Translate-8B** GGUF）は同梱されません。各モデル提供元の規約に同意のうえ、利用者ご自身でご用意・登録してください。
  - **重要**：本ソフトウェアの翻訳パイプラインおよび実績は **PLaMo-3（PLaMo-3-Translate-8B）のみを使用して構築・検証した成果物** です。他の LLM モデルでの動作・品質は未検証です。

---

## インストール方法・使用方法

詳しい手順は [導入ガイド (docs/INSTALL_GUIDE.md)](docs/INSTALL_GUIDE.md) をご覧ください。

1. [Releases (v1.3.0)](https://github.com/repogami-jpg/Aletheion/releases/tag/v1.3.0) から `AletheionSetupCenter_v1.3.0_x64_unsigned.zip`、ペイロード 4 ファイル、`SHA256SUMS.txt` をダウンロードし、`Get-FileHash -Algorithm SHA256` で照合します。
2. ZIP を解凍し、`AletheionSetupCenter\AletheionSetupCenter.exe` をダブルクリックして起動します（※未署名ビルドのため SmartScreen 警告が出た場合は、SHA-256 照合済みのうえで「詳細情報」→「実行」を選択）。
3. Setup Center で `HARDWARE SCAN` → `COMPATIBILITY` → `INSTALLATION` → `MODEL MANAGER` → `CONFIGURATION` の順に進めます。
4. インストール先フォルダから Aletheion を起動し、音声ファイルを指定して翻訳を開始します（※デスクトップショートカットは自動作成されません）。

---

## 性能測定結果・検証実績

詳細は [性能測定・検証実績 (docs/BENCHMARKS.md)](docs/BENCHMARKS.md) を参照してください。

- **検証環境**：Acer Predator Helios Neo 16 / Intel Core i7-14700HX / RAM 32GB / NVIDIA RTX 4070 Laptop GPU (8GB) / Windows 64-bit
- **開発者運用実績（報告値）**：対象音声総量 **約 379 時間** / 総処理時間 **約 90 時間** / ファイル処理成功率 **100%** / 翻訳生成成功率 **100%**（※翻訳内容の正確性・意味保持率は未定量化、生ログはプライバシー配慮のため非公開）。
- **リリース前自動検証（実測ログあり）**：全自動回帰テスト **23 / 23 PASS**（61.71s）、FFmpeg LGPL 実音声変換 **PASS**、GitHub Releases 全アセット実ダウンロード SHA-256 **5 / 5 MATCH**。
- **未実施事項（誠実開示）**：別 PC 実機検証（`BLOCKED — NO SECOND PC`）、実モデル長時間統合翻訳試験（`NOT RUN`）、コード署名（`NotSigned`）。

---

## 安全制御

- **GPU/CPU 温度・VRAM 監視**：異常加熱や VRAM 枯渇を検知して安全制御を行います。CPU 温度取得不可（`CPU_TEMP_UNKNOWN`）時は永続累積ガード（単発 15 分 / 累積 30 分 / クールダウン 10 分）が作動します。
- **プロセス＆CUDA 隔離**：`aletheion.exe` / `llama-server.exe` のプロセス監視および CUDA 12.1 / 12.4 パス隔離を実施。
- **安全更新＆データ保全**：更新失敗時は自動ロールバック。アンインストール時も既定で `data/`（モデル・辞書・翻訳データ・ログ）を **100% 保持** します。

---

## FAQ・トラブルシューティング

- **Q. 外部サーバーに音声や翻訳文が送信されますか？**  
  A. いいえ。100% ローカル PC 内で完結します（[PRIVACY_POLICY.md](PRIVACY_POLICY.md)）。
- **Q. 初回起動時に Windows Defender SmartScreen の警告が出ます。**  
  A. v1.3.0 は未署名（`NotSigned`）のため警告が表示されます。必ず `SHA256SUMS.txt` でハッシュ一致を確認のうえ実行してください。
- **Q. GPU エラーやポート 5001 競合が発生した場合は？**  
  A. Setup Center の `DIAGNOSTICS` 画面で自動診断・安全修復を実行してください。解決しない場合は [GitHub Issues](https://github.com/repogami-jpg/Aletheion/issues) へご報告ください。

---

## ライセンス

> **重要**：Aletheion 独自のソースコードおよび公式バイナリは **ソース閲覧可能・改変禁止（プロプライエタリ）** です。改変・派生物作成・無断再配布・無断商用利用は禁止されています。同梱・連携する第三者 OSS（FFmpeg LGPLv3 / `llama.cpp` MIT / PySide6 LGPLv3 等）の権利は一切制限しません。

- [LICENSE](LICENSE) / [EULA.md](EULA.md) / [COPYRIGHT.md](COPYRIGHT.md)
- [THIRD_PARTY_LICENSES/README.md](THIRD_PARTY_LICENSES/README.md) / [PRIVACY_POLICY.md](PRIVACY_POLICY.md) / [SECURITY.md](SECURITY.md) / [CONTRIBUTING.md](CONTRIBUTING.md)

---

気に入っていただけたら、右上の **Star** で応援していただけると開発の励みになります！
