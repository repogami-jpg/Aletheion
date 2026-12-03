# Third-Party Licenses（第三者ソフトウェアのライセンス）

Aletheion 独自コードの改変禁止条件（`LICENSE`）は、以下の第三者オープンソースコンポーネントに認められた権利（改変・再配布等）を制限しません。

1. **llama.cpp (`b12180`)** — MIT License（Copyright 2023-2026 The ggml authors）
   - 同梱 `runtime_llama_mit.zip` のみに適用。NVIDIA CUDA DLL は別途 EULA 確認対象として除外済み。
2. **FFmpeg (`N-129461-ga2c031c450-20261202`, `win64-lgpl-shared`)** — LGPLv3（`--disable-libx264 --disable-libx265`）
   - 同梱 `LICENSE_FFMPEG_LGPL.txt` 参照。Corresponding Source: `https://github.com/BtbN/FFmpeg-Builds` / `https://git.ffmpeg.org/ffmpeg.git`
3. **PySide6 (Qt for Python)** — LGPLv3（動的リンク維持）
4. **Python 3.10** — PSF License Version 2
5. **SentencePiece** — Apache License, Version 2.0
6. **python-dateutil** — BSD-3-Clause / Apache-2.0 Dual License
