<div align="center">

# Aletheion & Aletheion Setup Center

**API 課金ゼロ・外部送信ゼロ。あなたの NVIDIA GPU で完結する、高精度ローカル AI 音声文字起こし＆日本語翻訳システム**

[![Release](https://img.shields.io/badge/Release-v1.3.0-00d4ff?style=for-the-badge)](https://github.com/repogami-jpg/Aletheion/releases/tag/v1.3.0)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11%20(64--bit)-0078D6?style=for-the-badge&logo=windows)](https://github.com/repogami-jpg/Aletheion/releases)
[![GPU](https://img.shields.io/badge/GPU-NVIDIA%20CUDA-76B900?style=for-the-badge&logo=nvidia)](#システム要件)
[![Privacy](https://img.shields.io/badge/Privacy-100%25%20Local%20%2F%20Offline-2ea44f?style=for-the-badge)](PRIVACY_POLICY.md)

[ダウンロード (Releases)](https://github.com/repogami-jpg/Aletheion/releases/tag/v1.3.0) ・ [インストール手順](#クイックスタート導入起動手順) ・ [システム要件](#システム要件) ・ [ライセンス](LICENSE)

</div>

---

## なぜ Aletheion なのか？

クラウド翻訳サービスは便利ですが、**「長時間の音声を処理すると API 料金がかさむ」「社外秘や個人的な音声を外部サーバーに送りたくない」「専門用語やキャラクターの口調が毎回ブレる」** という悩みがつきまといます。

**Aletheion** は、Whisper（音声認識）とローカル LLM（GGUF モデル）を組み合わせ、**文字起こしから自然な日本語翻訳までを 100% 自分の PC 内だけで完結**させます。さらに専用の **Aletheion Setup Center** により、Python や CUDA の複雑な環境構築なしで導入・診断・更新・削除まで GUI で安全に行えます。

---

## 主な機能（できること）

| 機能 | 内容 |
|---|---|
| **100% ローカル処理・完全オフライン** | 音声・動画・文字起こし・翻訳結果はすべて PC 内で完結。外部 API への送信も、従量課金も一切ありません。 |
| **高精度な音声認識 × 日本語翻訳** | Whisper による高精度文字起こしと、手元のローカル LLM（GGUF）による文脈を踏まえた自然な日本語翻訳を連携実行します。 |
| **用語辞書・対訳学習・話者文脈** | 固有名詞・専門用語・話者ごとの文脈を管理し、長文やシリーズ作品でもブレない翻訳を実現します。 |
| **リアルタイム GPU/CPU 安全監視** | GPU/CPU 温度や VRAM 使用量を監視し、熱暴走やメモリ不足を未然に防ぎます。 |
| **専門知識不要の Setup Center** | ハードウェア診断・適合判定・オフライン展開・モデル登録・自動設定・異常修復・安全ロールバック更新・データ保全アンインストールを GUI で完結できます。 |

---

## こんな方におすすめ

- 英語の講義・技術動画・Podcast・配信アーカイブを、**API 料金を気にせず**日本語化したい方
- 機密データやプライベートな音声を、**クラウドに一切アップロードせず**文字起こし・翻訳したい方
- RTX 4070 などの NVIDIA GPU を活かして、**自分の手元のモデル（Whisper / GGUF）で本格的なローカル翻訳環境**を作りたい方
- Python や CUDA の依存関係エラーで消耗せず、**安全に導入・修復・アンインストール**したい方

---

## システム要件

- **OS**：Windows 10 / 11 (64-bit)
- **GPU**：NVIDIA GPU（VRAM 8GB 以上推奨 / NVIDIA ドライバ 551.61+ 推奨、531.14 未満非対応）
- **RAM / 空き容量**：RAM 16GB 以上推奨 / 空きストレージ 20GB 以上
- **AI モデル（B 方式）**：Whisper モデルおよび翻訳 LLM モデル（GGUF）は同梱されません。各モデル提供元の規約に同意のうえ、利用者ご自身でご用意・登録してください。

---

## クイックスタート（導入・起動手順）

1. **ダウンロード＆検証**  
   [Releases (v1.3.0)](https://github.com/repogami-jpg/Aletheion/releases/tag/v1.3.0) から以下をダウンロードし、`SHA256SUMS.txt` と一致することを確認します。
   - `AletheionSetupCenter_v1.3.0_x64_unsigned.zip`（Setup Center 本体）
   - `app.zip` / `runtime_llama_mit.zip` / `runtime_ffmpeg_lgpl.zip` / `manifest.sha256.json`（オフライン展開用ペイロード一式）
   ```powershell
   Get-FileHash -Algorithm SHA256 .\AletheionSetupCenter_v1.3.0_x64_unsigned.zip
   ```
2. **Setup Center の起動**  
   - `AletheionSetupCenter_v1.3.0_x64_unsigned.zip` を任意のフォルダに解凍します。
   - 解凍された `AletheionSetupCenter` フォルダを開き、直下の **`AletheionSetupCenter.exe`** をダブルクリックして起動します（依存ファイルは `_internal` フォルダにまとめられているため、起動用 EXE はこれ 1 つです）。
   - ※未署名ビルド（`NotSigned`）のため Windows Defender SmartScreen の警告が表示された場合は、SHA-256 照合済みのうえで「詳細情報」→「実行」を選択してください。
3. **オフライン展開＆モデル登録**  
   - ペイロード 4 ファイル（`app.zip` 等）を 1 つのフォルダ（例：`payloads\`）にまとめます。
   - Setup Center で `HARDWARE SCAN` → `COMPATIBILITY` → `INSTALLATION` の順に進み、展開先フォルダを指定します。
   - `MODEL MANAGER` で手元の Whisper / GGUF モデルを登録し、`CONFIGURATION` で安全設定を確認・承認します。
4. **インストール後の起動方法**  
   - 本バージョンではデスクトップ／スタートメニューのショートカットは自動作成されません。
   - インストール先フォルダ内の起動ファイル（および設定・診断・更新時は `AletheionSetupCenter\AletheionSetupCenter.exe`）から直接起動してください（右クリック →「ショートカットの作成」でデスクトップへ配置できます）。

---

## アンインストール＆トラブルシューティング

- **データ保全アンインストール**：Setup Center の `UPDATE CENTER` からアンインストールを実行できます。既定で利用者データ（`data/`：モデル・辞書・翻訳データ・ログ）は **100% 保持** されます。
- **自動診断・修復**：`DIAGNOSTICS` 画面で GPU 認識・Runtime・モデル・ポート 5001・空き容量を自動診断し、修復可能項目を安全修復できます。

---

## 検証範囲と既知の制約

本リリースは誠実な情報開示のため、検証済み範囲と未実施事項を明記しています。
- **検証済み**：開発者実機（Windows 64-bit / NVIDIA RTX 4070 Laptop 8GB）にて、インストール・起動・FFmpeg LGPL 実音声変換・更新ロールバック・アンインストール（`data/` 保全）・異常系を含む全 23 件の回帰テストに合格。
- **未実施 / 対象外**：別 PC 実機検証（`BLOCKED — NO SECOND PC`）、実モデル長時間統合翻訳試験（`NOT RUN`）、コード署名（`NotSigned`）、Microsoft Store (MSIX)。

---

## 利用許諾・関連文書

> **重要**：Aletheion 独自のソースコードおよび公式バイナリは **ソース閲覧可能・改変禁止（プロプライエタリ）** です。改変・派生物作成・無断再配布・無断商用利用は禁止されています。同梱・連携する第三者オープンソースライブラリ（FFmpeg LGPLv3 / `llama.cpp` MIT / PySide6 LGPLv3 等）の権利は一切制限しません。

- [LICENSE](LICENSE) / [EULA.md](EULA.md) / [COPYRIGHT.md](COPYRIGHT.md)
- [PRIVACY_POLICY.md](PRIVACY_POLICY.md) / [SECURITY.md](SECURITY.md) / [CONTRIBUTING.md](CONTRIBUTING.md)
- [THIRD_PARTY_LICENSES/README.md](THIRD_PARTY_LICENSES/README.md) / [RELEASE_NOTES_v1.3.0.md](RELEASE_NOTES_v1.3.0.md)

---

気に入っていただけたら、ぜひ右上の **Star** を押して応援していただけると開発の励みになります！
