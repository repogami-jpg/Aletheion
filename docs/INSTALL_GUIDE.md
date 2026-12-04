# Aletheion 導入ガイド（一般ユーザー向け）

初めて Aletheion を導入する方向けのステップバイステップ手順です。

---

## 1. ダウンロード方法

1. [GitHub Releases (v1.3.0)](https://github.com/repogami-jpg/Aletheion/releases/tag/v1.3.0) を開きます。
2. 以下の **6 ファイル** をすべてダウンロードします：
   - `AletheionSetupCenter_v1.3.0_x64_unsigned.zip`
   - `app.zip`
   - `runtime_llama_mit.zip`
   - `runtime_ffmpeg_lgpl.zip`
   - `manifest.sha256.json`
   - `SHA256SUMS.txt`
3. 改ざん防止のため、PowerShell で SHA-256 を確認します：
   ```powershell
   Get-FileHash -Algorithm SHA256 .\AletheionSetupCenter_v1.3.0_x64_unsigned.zip
   ```
   出力されたハッシュ値が `SHA256SUMS.txt` と一致すれば安全です。

---

## 2. インストール方法と初回起動

1. `AletheionSetupCenter_v1.3.0_x64_unsigned.zip` を右クリック →「すべて展開」で任意のフォルダへ解凍します。
2. 残りの 4 ファイル（`app.zip`, `runtime_llama_mit.zip`, `runtime_ffmpeg_lgpl.zip`, `manifest.sha256.json`）を 1 つのフォルダ（例：`payloads\`）にまとめます。
3. 解凍した `AletheionSetupCenter` フォルダ内の **`AletheionSetupCenter.exe`** をダブルクリックして起動します。
   - **SmartScreen 警告が出た場合**：未署名ビルド（`NotSigned`）のため警告が表示されます。手順 1 で SHA-256 を確認済みであれば、「詳細情報」→「実行」をクリックしてください。
4. Setup Center の画面に沿って以下を進めます：
   - **HARDWARE SCAN**：GPU / VRAM / RAM / 空き容量を自動確認
   - **COMPATIBILITY**：動作適合性を判定
   - **INSTALLATION**：`payloads\` フォルダとインストール先フォルダを指定してオフライン展開
   - **MODEL MANAGER**：ご自身で用意した Whisper モデルおよびローカル LLM（GGUF）を登録
   - **CONFIGURATION**：GPU 温度上限などの安全設定を確認・承認

---

## 3. 音声ファイルの指定・翻訳開始・結果確認

1. インストール先フォルダから Aletheion 本体を起動します（※ショートカットは自動作成されないため、必要に応じて右クリック →「ショートカットの作成」でデスクトップへ配置してください）。
2. **モード設定画面**で、処理したい音声・動画ファイル（またはフォルダ）を指定します。
3. 必要に応じて **用語辞書**・**対訳学習**・**話者文脈** を設定します。
4. **翻訳開始** をクリックすると、ローカル GPU 上で Whisper 文字起こし → ローカル LLM 翻訳が自動実行されます。
5. 処理中は **GPU/処理監視画面** で温度・VRAM・進捗を確認できます。
6. 完了後、指定した出力フォルダ（および `data/` 配下）に翻訳結果ファイルが保存されます。

---

## 4. エラー発生時の対応

| 症状 | 対処方法 |
|---|---|
| **SmartScreen でブロックされる** | `SHA256SUMS.txt` でハッシュ一致を確認後、「詳細情報」→「実行」を選択してください。 |
| **GPU が認識されない / CUDA エラー** | NVIDIA ドライバを 551.61 以上へ更新し、Setup Center の `DIAGNOSTICS` で再診断してください。 |
| **ポート 5001 が使用中** | 他のローカル LLM サーバーを終了し、`DIAGNOSTICS` の修復機能を実行してください。 |
| **温度・VRAM 警告で停止した** | PC の冷却状態を確認し、より軽量な量子化モデル（例：Q4_K_M）を選択してください。 |
| **解決しない場合** | [GitHub Issues](https://github.com/repogami-jpg/Aletheion/issues) に OS・GPU・エラー内容を添えてご報告ください。 |
