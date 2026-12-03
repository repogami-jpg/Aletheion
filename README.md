# Aletheion & Aletheion Setup Center

**Aletheion** は、NVIDIA GPU 上で完全ローカル動作する高精度 AI 音声文字起こし＆日本語翻訳システムです。**Aletheion Setup Center** を用いることで、Python や CUDA の専門知識なしで安全に導入・診断・更新・削除できます。

> **利用許諾に関する重要なお知らせ**：Aletheion 独自コードは **ソース閲覧可能・改変禁止（プロプライエタリ）** です。改変・派生物作成・無断再配布・無断商用利用は禁止されています。詳細は [LICENSE](LICENSE) および [EULA.md](EULA.md) をご確認ください。

## システム要件
- **OS**：Windows 10 / 11 (64-bit)
- **GPU**：NVIDIA GPU（VRAM 8GB 以上推奨、NVIDIA ドライバ 551.61+ 推奨 / 531.14 未満非対応）
- **RAM / 空き容量**：RAM 16GB 以上推奨 / 空きストレージ 20GB 以上
- **モデル（B 方式）**：Whisper モデルおよび翻訳 LLM モデル（GGUF）は同梱されません。利用者ご自身でご用意・登録してください。

## インストール・起動手順
1. **ダウンロード＆検証**：GitHub Releases から以下をダウンロードし、`SHA256SUMS.txt` と一致することを確認します。
   - `AletheionSetupCenter_v1.3.0_x64_unsigned.zip`（Setup Center 本体）
   - `app.zip` / `runtime_llama_mit.zip` / `runtime_ffmpeg_lgpl.zip` / `manifest.sha256.json`（オフライン展開用ペイロード一式）
2. **Setup Center の起動**：
   - `AletheionSetupCenter_v1.3.0_x64_unsigned.zip` を任意のフォルダに解凍します。
   - 解凍された `AletheionSetupCenter` フォルダを開き、直下にある **`AletheionSetupCenter.exe`** をダブルクリックして起動します（依存ファイルは `_internal` フォルダにまとめられているため、起動用 EXE はこれ 1 つです）。
   - ※未署名ビルドのため Windows Defender SmartScreen の警告が表示された場合は、SHA-256 照合済みのうえで「詳細情報」→「実行」を選択してください。
3. **オフライン展開**：
   - ペイロード 4 ファイル（`app.zip` 等）を任意の 1 つのフォルダ（例：`payloads\`）にまとめます。
   - Setup Center で `HARDWARE SCAN` → `COMPATIBILITY` → `INSTALLATION` の順に進み、ペイロードフォルダとインストール先フォルダを指定して展開します。
4. **モデル登録・設定**：
   - `MODEL MANAGER` で手元の Whisper / GGUF モデルを登録し、`CONFIGURATION` で安全設定を確認・承認します。
5. **インストール後の起動方法**：
   - 本バージョンではデスクトップ／スタートメニューのショートカットは自動作成されません。
   - インストール先フォルダ内の起動ファイル（および設定・診断・更新時は `AletheionSetupCenter\AletheionSetupCenter.exe`）から直接起動してください。よく使う場合は右クリック →「ショートカットの作成」でデスクトップへ配置できます。

## アンインストール手順
- Setup Center の `UPDATE CENTER` からアンインストールを実行します。既定で利用者データ（`data/`：モデル・辞書・翻訳データ・ログ）は 100% 保持されます。

## トラブルシューティング
- `DIAGNOSTICS` 画面で GPU 認識・Runtime・モデル・ポート 5001・空き容量を自動診断し、修復可能項目を安全修復できます。
- 関連文書：[LICENSE](LICENSE) / [EULA.md](EULA.md) / [COPYRIGHT.md](COPYRIGHT.md) / [PRIVACY_POLICY.md](PRIVACY_POLICY.md) / [SECURITY.md](SECURITY.md) / [CONTRIBUTING.md](CONTRIBUTING.md) / [THIRD_PARTY_LICENSES/README.md](THIRD_PARTY_LICENSES/README.md)
