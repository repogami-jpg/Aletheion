# Aletheion Setup Center v1.3.0-lgpl-e2e Release Notes

- **配布形式**: EXE 版（`AletheionSetupCenter.exe`, `--onedir` / `--noupx`）＋ オフラインペイロード（`app.zip` / `runtime_llama_mit.zip` / `runtime_ffmpeg_lgpl.zip`）
- **起動方法**: `AletheionSetupCenter_v1.3.0_x64_unsigned.zip` を解凍し、`AletheionSetupCenter\AletheionSetupCenter.exe` をダブルクリックして起動します（※デスクトップショートカットは自動作成されません。詳細は [README.md](README.md) 参照）。
- **署名状態**: **`NotSigned`**（未署名）
  - 実行時に Windows Defender SmartScreen の警告が表示される場合があります。
  - 実行前に必ず [SHA256SUMS.txt](SHA256SUMS.txt) と一致することを確認してください：
    ```powershell
    Get-FileHash -Algorithm SHA256 .\AletheionSetupCenter_v1.3.0_x64_unsigned.zip
    ```
- **動作環境**: Windows 10/11 (64-bit) / NVIDIA GPU (VRAM 8GB+ 推奨) / RAM 16GB+ / 空き 20GB+
- **利用条件**: Aletheion 独自コードは閲覧可能・改変禁止・無断再配布禁止（[LICENSE](LICENSE) / [EULA.md](EULA.md) 参照）。AI モデルは利用者用意（B 方式）。第三者ライブラリ（FFmpeg LGPLv3 / `llama.cpp` MIT 等）の権利は [THIRD_PARTY_LICENSES/README.md](THIRD_PARTY_LICENSES/README.md) を参照してください。
- **検証範囲と既知の制約（未実施事項の明記）**:
  - 開発者実機（Predator Helios Neo 16 / RTX 4070 Laptop 8GB / Windows 64-bit）にて、インストール・初回起動・FFmpeg LGPL 実音声変換・更新ロールバック・アンインストール（`data/` 保全）・異常系 E1〜E7 を含む全 23 件の回帰テストに合格しています。
  - **別 PC 実機検証**：未実施（`BLOCKED — NO SECOND PC`）。
  - **実モデル（Whisper large-v3 / PLaMo-3-Translate-8B）長時間統合翻訳試験**：未実施（`NOT RUN`）。
  - **コード署名 / Microsoft Store (MSIX)**：本リリース対象外。
- **SHA-256 チェックサム**: 同梱の [SHA256SUMS.txt](SHA256SUMS.txt) を参照してください。
