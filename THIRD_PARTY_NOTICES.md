# Third-Party Notices & Attributions

This repository adapts and builds upon open-source skill frameworks, video effects, anti-slop design craft, and open models from the projects below. Each project's copyright notice and license terms are preserved in full.

---

## 1. `sergebulaev/instagram-skills`
- **Repository:** https://github.com/sergebulaev/instagram-skills
- **License:** MIT License
- **Copyright:** Copyright (c) 2026 Sergey Bulaev
- **Used / Adapted In:**
  - `.agents/skills/caption-writer/` (Instagram hook categories IG1–IG10, caption fold rules, hashtag sizing)
  - `.agents/skills/humanizer/` (multi-pass AI-tell scrubbing and 50-point audit scoring structure)
  - `.agents/skills/trend-hook-extractor/` (Apify/browser trend extraction and Outlier Multiple concept)

```text
MIT License

Copyright (c) 2026 Sergey Bulaev

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 2. `coreyhaines31/marketingskills`
- **Repository:** https://github.com/coreyhaines31/marketingskills
- **License:** MIT License
- **Copyright:** Copyright (c) 2025 Corey Haines
- **Used / Adapted In:**
  - `.agents/skills/caption-writer/` (direct-response copywriting structures)
  - `.agents/skills/humanizer/` (editorial copy-editing passes)
  - `.agents/skills/paid-ads-creative/` (`ads` / `ad-creative` 3×2 testing matrix, static templates, and character-limit validation)

```text
MIT License

Copyright (c) 2025 Corey Haines

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 3. `Jakeschincariol/instagram-agent-skill`
- **Repository:** https://github.com/Jakeschincariol/instagram-agent-skill
- **License:** MIT License
- **Copyright:** Copyright (c) 2026 Jake Schincariol
- **Used / Adapted In:**
  - `.agents/skills/trend-hook-extractor/scripts/hook_and_beat_scorer.py` (hook scoring rubric, beat-sheet timing, and swipe-file ranking patterns)

```text
MIT License

Copyright (c) 2026 Jake Schincariol

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 4. `vibha-ramprakash/claude-video-effects`
- **Repository:** https://github.com/vibha-ramprakash/claude-video-effects
- **License:** MIT License
- **Copyright:** Copyright (c) 2026 Vibha Ramprakash
- **Used / Adapted In:**
  - `engines/video/effects/` & `.agents/skills/video-effects/` (security-hardened, Docker-native 51 face-tracking & person-segmented talking-head Reel effects with OpenCV Zoo ONNX segmentation fallback and brand-theming extensions)
- **Bundled Models & Fonts (Separate Licenses):**
  - `yunet.onnx` — OpenCV Zoo `face_detection_yunet_2023mar` (MIT License) — https://github.com/opencv/opencv_zoo
  - `human_segmentation_pphumanseg_2023mar.onnx` — OpenCV Zoo PP-HumanSeg (Apache License 2.0) — https://github.com/opencv/opencv_zoo
  - `selfie_segmenter.tflite` — Google MediaPipe Selfie Segmenter (Apache License 2.0)
  - Fonts in `engines/video/effects/fonts/` — SIL Open Font License (OFL) / Apache License 2.0 (see individual `OFL-*.txt` and `LICENSE-*.txt` files)

```text
MIT License

Copyright (c) 2026 Vibha Ramprakash

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 5. `Nutlope/hallmark`
- **Repository:** https://github.com/Nutlope/hallmark
- **License:** MIT License
- **Copyright:** Copyright (c) 2026 Hallmark contributors
- **Used / Adapted In:**
  - `.agents/skills/hallmark/` (Docker-isolated anti-slop web/storefront design skill, craft reference themes, and `sloplint.mjs` linter)

```text
MIT License

Copyright (c) 2026 Hallmark contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 6. Conceptual Inspiration Note (`faceless-shorts`)
The Docker-isolated short-form video rendering architecture in `.devcontainer/` and `engines/video/` drew high-level inspiration from the concept of containerized short-form video generation (`faceless-shorts` / `nafay3d`), such as running `ffmpeg` and Python media tooling inside an isolated container rather than installing packages on the host OS. **Zero source code, templates, story scripts, drawings, or vendored assets from `faceless-shorts` are included or redistributed in this repository.**
