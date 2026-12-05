# EL COACH — voice-over animated reel kit (approved 2026-11-29)

Reusable pipeline behind the approved reel "شهر من غير جيم" (v2). It contains no voice, transcript or render: those stay out of this public repo.

| Step | Command (run in a per-reel folder in the scratchpad) |
|---|---|
| 0. Fonts | `sh fetch_fonts.sh` (Cairo + Inter) and symlink `fonts/` next to the HTML |
| 1. Voice | download the m4a from the creator's Drive link → `ffmpeg -i vo.m4a -ac 1 -ar 48000 -f f32le vo48.f32` |
| 2. Cut pauses | `python3 -I tighten.py vo48.f32 vo_tight.f32 map.json [-27] [9]` (gaps ≥ 0.12 s below −27 dB **and** 9 dB under the local voice level, keep 45 ms each side; noisy room → `-24`). Trim any trailing room noise first. → wav + 16 kHz f32 |
| 3. Transcribe | `wenv/bin/python -I asr.py large-v3 vo_tight16.f32 asr.json prompt.txt` twice (with the corrected transcript as prompt, and with an empty prompt). Verify unclear words on the ORIGINAL audio with crops; ask the creator, never guess. |
| 4. Word timing | write `transcript.txt` (exact spoken words, spelling fixed only) → `python3 -I wordalign.py` → `words.json` → `words.js` |
| 5. Animate | copy `engine-template.html` → `reel.html`; one scene per idea, every scene starts on a spoken word; fast, playful motion |
| 6. Render | `node render.js <worker> 4` ×4 in parallel (30 fps PNG → x264 segments); preview with `shot.js` + `sheet.py` |
| 7. SFX + mix + encode + QA | edit EVENTS in `sfx_lib.py` → `python3 -I sfx_lib.py` → `sh mix_encode.sh <dur> out.mp4` |
| 8. Cover | `node shot_cover.js "v=light&kicker=..&h1=..&h2=.." cover.png` → **1080×1920** (see below) |

**Approved specs**
- Video: 1080×1920, 30 fps, H.264 High CRF 14, yuv420p BT.709, AAC 320k. Loudness −14 LUFS / −1.5 dBTP.
- SFX mixed at `volume=0.35` (about −6 dB vs the first version), always well under the voice. No music unless asked.
- Captions: word by word, spoken word in lime #C8FF2E, ≤ ~5 words per line, y = 1410; graphics between y = 260 and 1360.
- **Cover size: 1080×1920 (Instagram Reels cover).** The design sits in the centre 1080×1350 block, so it is fully visible in the 3:4 profile-grid crop. Light version preferred; dark on request.

**Footage + behind-the-subject text (iPhone HLG HDR)** — approved 2026-12-02
- Mattes: `wenv/bin/python -I seg_matte.py <tonemapped-proxy-frames> <out> isnet-general-use` (rembg, approved; birefnet runs out of memory here). Proxies are tone-mapped for analysis only and never delivered.
- Base: footage only cropped/zoomed/scaled in 10-bit (`select` by frame, `scale eval=frame` + `crop`), black between clips, ffv1 intermediate.
- Graphics: two Chromium passes with transparent background (`?layer=front`, `?layer=behind`). `comp_hlg.py` masks the behind layer with the body matte, converts sRGB graphics to BT.2020 HLG (white at ~75 %), and streams yuva444p10le to `overlay=format=yuv420p10` → x265 Main10, HLG tags.
- QA: the graphic-free footage must match the base (mean Y identical; only encoder noise).

**Pause removal v2 (used on «إزاي ترجع للتمرين؟ بارت 2», 2026-12-05)** — `tighten_asr.py in48.f32 asr_on_original.json out48.f32 [protect a:b,...]`.
Cuts every real pause (long deep silences always; shorter silences only where the next word starts) and never a consonant closure inside a word.
Always run the unprompted ASR on the result and compare with the original: if a word comes out wrong (e.g. «افتكر» → «تكرر»), protect that span and re-run.
