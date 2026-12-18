# Changelog

## v2.1.0 (2026-12-16)
- **133 言語 100% 実機検証完了（133/133 VERIFIED）**：全 133 言語定義を完備し、低リソース・複文字体系言語向け文字体系ガイド＆反復防止を導入（RTX 4070 Laptop 8GB + Ollama `gemma4-e4b-kxl` / `qwen3:8b` で 133/133 実機確認）。
- **長文高速翻訳 60 秒切り達成**：PLaMo-3-Translate-8B（`-ngl 99 -np 8 -c 8192`・8文まとめ送り×8並列）で **4,136 語を 54.75 秒（4,532.6 語/分）**・VRAM 5,575 MiB・GPU 65.02℃ で完走。
- **ローカル LLM 汎用対応＆GUI 自動検出**：KoboldCPP (`:5001`) / llama.cpp (`:8080`) / Ollama (`:11434`) / LM Studio (`:1234`) の自動検出ボタン、通信エラー時の自動リトライ＆失敗行再翻訳、文体統一（自動 / 常体 / 敬体）を追加。
- **URL 翻訳＆対訳学習 E2E 検証 PASS**：HTML 本文抽出・CAPTCHA/403 安全停止・対訳自動分類＆Few-Shot 引き出しを実測確認。
- **品質保証・耐障害性強化**：OS レベル排他ロック（Windows `msvcrt.locking` / Linux WSL2 `fcntl.flock` 実測）、孤立サロゲート・NaN/Inf・境界値ガード、本番無改変 AST 実変異テスト 100% KILLED。
- **通常版 UX 大幅強化**：`→` 固定・`English（英語）` 形式の 133 言語任意ペア選択 UI（非日英ペア選択時の多言語モデル自動切替）、翻訳完了時の自動要約（`_summary.md`）＆対訳 HTML（`_bilingual.html`）同時生成、推定所要時間プレビュー、出力フォルダワンクリック起動、クリップボード即翻訳トグルを追加。

## v1.3.0-lgpl-e2e (2026-12-03)
- FFmpeg LGPLv3 Shared (`win64-lgpl-shared`, `--disable-libx264 --disable-libx265`) 実バイナリをオフラインペイロードへ統合。
- Predator Helios Neo 16 実機での実音声 WAV/FLAC 変換・異常系 7 項目・更新ロールバック・`data/` 100% 保全 E2E 検証 PASS（23/23）。
- GitHub 公開用リポジトリ文書一式（改変禁止独自 `LICENSE` / `EULA.md` / `CONTRIBUTING.md` 等）を整備。

## v1.2.1-gm04-rc (2026-12-03)
- マニフェストおよび `THIRD_PARTY_LICENSES.md` のバージョン整合、MIT ライセンス全文同梱、`pytest.ini` 整備。

## v1.0.0 (2026-12-02)
- Aletheion Setup Center（全 8 モジュール＋NEURAL COMMAND 8 画面 UI＋`--onedir --noupx` ビルド）初回完成。
