# Reel-editing — entry point for Claude Code

This repository hosts **Reel Studio** (RC1.10, EL COACH edition): Abdulrahman's production system for 9:16 Arabic fitness/coaching Reels
(HyperFrames renderer + Remotion/Three.js/Lottie inserts + FFmpeg/Python audio and QA).

## Start of every session
1. If `reel-studio/CLAUDE.md` exists → read it, then `reel-studio/MASTER_WORKFLOW.md`. Those are the rules; this file only points to them.
   Make sure the canonical path exists: `[ -e /home/user/reel-studio ] || ln -s /home/user/Reel-editing/reel-studio /home/user/reel-studio`
   and that the runtimes exist (`reel-studio/.venv`, `reel-studio/.hf`, `reel-studio/engine/remotion/node_modules`); if not, run the install in step 2 from "sh engine/setup.sh" on.
2. If `reel-studio/` is missing (fresh cloud container — this repo is public, so the studio is NOT committed): ask the creator to upload the
   Reel Studio zip (or point to a private artifact), verify its SHA-256 (RC1.10 EL COACH: `7af32025339da43acafc9c9b80042b8bf52ee45a70863ad179beabb433299d59`), then:
   ```sh
   cd /home/user/Reel-editing && unzip -q <zip> && ln -sfn /home/user/Reel-editing/reel-studio /home/user/reel-studio
   cd reel-studio && sh engine/setup.sh && (cd engine/remotion && npm ci) && .hf/node_modules/.bin/hyperframes browser ensure && sh bin/selftest
   ```
   Expect 67 passed / 0 failed / 4 skipped. Never upgrade pinned versions.
3. New footage uploaded → `MASTER_WORKFLOW.md` stage 0 onward. Do not edit anything unless the creator asked for production.

## ⛔ Permanent creator rule — NEVER modify the footage (2026-11-01)
Never change the original footage's colour, white balance, lighting, exposure, brightness, contrast, saturation, highlights/shadows,
sharpness, noise/grain, and never apply a LUT, grade, filter or "look" — not subtly, not to "fix" it, not on finished reels brought back for changes.
Edit only what surrounds the footage: cuts/timing, text, captions, graphics, transitions, framing (punch-ins/reframes), sound and music.
Only technical exception: a high-quality re-encode (no sharpening/denoise). HDR (iPhone HLG) sources stay HDR and untouched: graphics are
rendered alone (`GEN.overlay`, alpha MOV) and composited onto the original footage in 10-bit, delivered as HEVC Main10 HLG
(reference: `reel-studio/reels/reel-1102/build/composite.sh`). Verify on the delivered file that graphic-free footage is unchanged.
If the footage looks wrong, tell the creator; never correct it unasked. This rule overrides any older note that mentions grading.

## ✅ Approved editing standard (creator approval, 2026-11-01)
Reference: **reel-1102 v2** — Adam transformation, HDR (`deliveries/v2/final_reel.mp4`, MD5 `4abed917d73a76f2bdaaabf718556942`). Never modify it.
1. **RAW footage preserved** — footage, lighting, exposure, contrast, colour, skin texture and image quality untouched (rule above).
2. **Creative editing at that level** — hand-designed typography, word-by-word captions with the spoken word in lime, cards with a lime edge,
   pills, checklists that grow with the words, counters, purposeful graphic transitions, framed end card — all as layers over the footage
   (reference build: `reel-studio/reels/reel-1102/build/gfx.mjs`).
3. **No creative simplification** — footage preservation is never a reason for basic captions or simple editing.
4. **Video-specific direction** — every new video gets its own creative concept from its own content, at the same quality. Never copy reel-1102's devices blindly.
5. **Workflow** — the creator sends footage + instructions; analyse → plan → build → verify (footage unchanged, captions, audio gates) → deliver.

## Hard rules (summary — full list in reel-studio/CLAUDE.md)
- This GitHub repo is **PUBLIC**: never commit or push footage, renders, voice files, brand assets, transcripts or the studio itself unless the creator explicitly decides so.
- Music: a low, licensed bed under the voice on every reel (voice ≥ 18 dB above it; credit in the caption). Never invent or rewrite the creator's Arabic. Never overwrite `deliveries/`, `releases/` or approved masters.
- Report only measured results; unverified = UNKNOWN. Audio is never "approved" until the creator has listened.
- No paid services, global config changes or new packages without approval.

## 🎙️ Voice-over animated reels — standing creator instructions (2026-11-29, apply from the next reel)
Format: fully animated 9:16 reel built on the creator's recorded voice-over (no footage). The creator's own words in Egyptian Arabic override any written script.
1. **Source** — the voice-over comes from the Google Drive folder the creator links. Download it, transcribe it word by word, and treat the recording as the master. If it can't be accessed, say so immediately.
2. **Captions = exactly what was said** — word-level timing (faster-whisper large-v3 in a scratch venv, approved 2026-11-23). Fix only spelling of ASR errors and verify every unclear word against the original audio across several runs. **Never guess**: ask the creator about any word that stays unclear. Watch for ASR hallucinations at the end of clips (e.g. «اشتركوا في القناة» where the audio is silent).
3. **Cut the pauses hard** — remove every pause/hesitation that isn't important to the delivery. Keep only short natural breaths and pauses that are clearly intentional and dramatic. Never cut into words. Re-transcribe the cut audio to prove no word was lost.
4. **SFX quieter** — approved level: SFX bed mixed at `volume=0.35` (~6 dB below the first 2026-11-29 cut), always clearly under the voice. No music unless the creator asks for it (they add music themselves).
5. **Animation: faster, slicker, more playful** — quick, energetic motion: elements that run, bounce, snap and play. Fast cuts between beats, no static moments or dead frames, while staying clean and premium. Every visual still explains what is being said.
6. **Brand** — near-black + lime (#C8FF2E) + off-white, Cairo (Arabic) / Inter (English) as used so far, "EL COACH" as a text wordmark (no logo file available — never invent one).
7. **Covers** — approved size **1080×1920 (Instagram Reels cover)**, design centred in the middle 1080×1350 so it survives the 3:4 grid crop. Light version is the default (dark only on request). Minimal, short Arabic headline, spell-checked. Template: `vo-reel-kit/cover-template.html`.
8. Deliver the MP4 + covers; report measured QA (frames, black/freeze check, LUFS/peak, A/V offset). Audio is not approved until the creator listens.

## 🏁 Approved project & toolkit (creator approval, 2026-11-29)
- **Approved reference:** «شهر من غير جيم» v2 (voice-over animated reel, 41.8 s, 1254 frames, −14.8 LUFS). MD5 of the delivered MP4: `d525d4ad40058e96358efd6cc8595214`; light cover 1080×1920: `6dc12a1c56f65c99859d361afed94f6c`. Renders are not in the repo (public); match this level on every new VO reel.
- **Toolkit:** `vo-reel-kit/` (pause cutting, word-level ASR + alignment, deterministic HTML engine, parallel renderer, SFX bed, mix/encode/QA, cover template). Read `vo-reel-kit/README.md` and follow it for every voice-over reel. These parameters are approved: change them only when the creator asks.
- Delivery: MP4 as a file attachment + the light cover (1080×1920). If a PDF is requested, it's a storyboard (key frames + exact caption text + QA): a video can't play inside a PDF.

## 🖼️ Exercise posters — approved style (creator approval, 2026-12-03)
- Template: `vo-reel-kit/poster-template.html` (+ `shot_poster.js`). Size 1080×1920, light background, brand lime/black.
- **Keep it minimal**: only the exercise name **in English** (big, key word on a lime block), a pose illustration with the **working muscle highlighted in lime** (short English muscle label), and the EL COACH wordmark. No Arabic explanation, steps, cards or extra text — the creator rejected the busy version.
- Each exercise is a separate image file. All content stays inside the centre so it also works as a Reels cover.
