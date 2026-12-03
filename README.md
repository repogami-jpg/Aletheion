# Aletheion & Aletheion Setup Center

**Aletheion** は、NVIDIA GPU 上で完全ローカル動作する高精度 AI 音声文字起こし＆日本語翻訳システムです。**Aletheion Setup Center** を用いることで、Python や CUDA の専門知識なしで安全に導入・診断・更新・削除できます。

> **利用許諾に関する重要なお知らせ**：Aletheion 独自コードは **ソース閲覧可能・改変禁止（プロプライエタリ）** です。改変・派生物作成・無断再配布・無断商用利用は禁止されています。詳細は [LICENSE](LICENSE) および [EULA.md](EULA.md) をご確認ください。

## システム要件
- **OS**：Windows 10 / 11 (64-bit)
- **GPU**：NVIDIA GPU（VRAM 8GB 以上推奨、NVIDIA ドライバ 551.61+ 推奨 / 531.14 未満非対応）
- **RAM / 空き容量**：RAM 16GB 以上推奨 / 空きストレージ 20GB 以上
- **モデル（B 方式）**：Whisper モデルおよび翻訳 LLM モデル（GGUF）は同梱されません。利用者ご自身でご用意・登録してください。

## インストール手順
1. GitHub Releases から `AletheionSetupCenter` 一式および `payloads/`、`SHA256SUMS.txt` をダウンロードし、SHA-256 を照合します。
2. `AletheionSetupCenter.exe` を起動します（※未署名ビルドの場合は SmartScreen 警告が表示されます）。
3. `HARDWARE SCAN` → `COMPATIBILITY` → `INSTALLATION` の順に進め、任意のフォルダへオフライン展開します。
4. `MODEL MANAGER` で手元の Whisper / GGUF モデルを登録し、`CONFIGURATION` で安全設定を確認・承認します。

## アンインストール手順
- Setup Center の `UPDATE CENTER` からアンインストールを実行します。既定で利用者データ（`data/`：モデル・辞書・翻訳データ・ログ）は 100% 保持されます。

## トラブルシューティング
- `DIAGNOSTICS` 画面で GPU 認識・Runtime・モデル・ポート 5001・空き容量を自動診断し、修復可能項目を安全修復できます。
- 関連文書：[LICENSE](LICENSE) / [EULA.md](EULA.md) / [COPYRIGHT.md](COPYRIGHT.md) / [PRIVACY_POLICY.md](PRIVACY_POLICY.md) / [SECURITY.md](SECURITY.md) / [CONTRIBUTING.md](CONTRIBUTING.md) / [THIRD_PARTY_LICENSES/README.md](THIRD_PARTY_LICENSES/README.md)
