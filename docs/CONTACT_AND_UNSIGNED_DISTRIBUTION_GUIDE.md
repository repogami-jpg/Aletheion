# 未署名配布の利用者向け安全ガイド ＆ 問い合わせ窓口リスク評価

## 1. 未署名（`NotSigned`）配布に関する重要事項（Phase 5）
- 現在の `AletheionSetupCenter.exe` は **未署名（`Get-AuthenticodeSignature` = `NotSigned`）** です。
- そのため、Windows 初回起動時に **Microsoft Defender SmartScreen**（「Windows によって PC が保護されました」）が表示される場合があります。
- 利用者は実行前に必ず以下の PowerShell コマンドで `SHA256SUMS.txt` と一致することを検証してください：
```powershell
Get-FileHash .\AletheionSetupCenter_v1.3.0_x64_unsigned.zip -Algorithm SHA256
Get-FileHash .\app.zip -Algorithm SHA256
Get-FileHash .\runtime_llama_mit.zip -Algorithm SHA256
Get-FileHash .\runtime_ffmpeg_lgpl.zip -Algorithm SHA256
```

## 2. プライバシーポリシー問い合わせ窓口の運用リスク比較（Phase 4）
| 窓口候補 | メリット | リスク・注意点 |
| :--- | :--- | :--- |
| **GitHub Issues / Security Advisories**（推奨） | 個人メールアドレス非公開でスパム・個人情報漏えいを防止 | 公開 Issue は第三者から閲覧可能（個人情報投稿禁止の注意書き必須） |
| **専用メールアドレス公開** | 非公開で個別問い合わせを受付可能 | スパム・フィッシング標的化・個人アドレス流出リスク（必ず専用エイリアスを使用） |

※ 連絡先は未確定のため捏造せず、オーナー承認後に `PRIVACY_POLICY.md` 第 3 項へ実値を記入する。
