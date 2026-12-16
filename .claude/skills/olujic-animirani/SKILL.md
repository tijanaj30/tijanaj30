---
name: olujic-animirani
description: ANIMIRANI segment for Laboratorija Olujić — hand-drawn stick-figure (stickman) animated Instagram reels, 9:16, built from the client's script + voice-over. Use only when the client asks for an animated / "animirani" / stick-figure reel for Olujić. Colours and fonts come from the `olujic` skill (profile palette). Do not use for live-footage reels or interviews (use `olujic`).
---

# Olujić — ANIMIRANI (animated stick-figure reels)

The user speaks Serbian; reply in Serbian. Colours & fonts: see the `olujic` skill → "Profile palette" and "Fonts".
**Workflow:** wait until the client sends the script/storyboard + voice-over and says **"kreni"**. The storyboard is only a guide — follow what the voice actually says, scene changes may be freer.
Approved reference result: `olujic/animirani_pocni_od_sebe/verzije/v6_viralna_final.mp4` (+ `thumbnail_viralna.jpg`).

## Look (approved Dec 2026)
- Ivory paper `#F5F2EC` + subtle grain; black-ink hand-drawn illustrations with light grey wash; **burgundy `#783B3B` is the only colour** (scarf, circles, sun, sand, key words).
- Recurring main character: stick figure, big round head, **three hair strands, burgundy scarf** (`assets/likovi/lik_referenca.jpg`, Higgsfield job `a29de836-3c15-4695-9586-a1d25b81f7c8` — pass it as `image_references` for every new scene so he stays the same).
- Scenes are rich AI illustrations (Nano Banana Pro, `image_references` = the character), never flat clip-art. Story photos = polaroids (white frame, handwritten year bottom-right).
- Must play as a continuous reel, not a slideshow: brush-wipe reveals, slow push-ins, polaroids drop in → big → grid, timeline rewind, AI-motion clips (Seedance 2.5 image-to-video from the illustration, 720p, no audio, ~35 credits / 5–6 s) for key moments.
- Illustrate what is said (e.g. teeth → he looks at crooked teeth in a hand mirror; "odložili odluku" → hourglass with burgundy sand; "jednog dana…" → thought bubbles beside/above the head, never over the face).
- Smiling rules for this topic: in the past photos he never shows teeth (closed lips / hand over mouth / gentle closed-mouth smile — not necessarily sad); the payoff at the end is a big open smile.
- Signpost year: white handwriting with a thin ink outline **exactly on the arrow board**, tilted with the board.

## Captions / text (viral style that the client approved)
- Font: **Playfair Display** (not sans). Chunks of 1–3 words in fixed groups (break on punctuation/pauses) — a word is never repeated in two consecutive chunks. Each word fades/rises in **gently when it is spoken**; the small pop only on key words (burgundy italic). A single emotional word may stand alone, big (e.g. "nasmejali." 150 px, held ~1 s).
- **Safe zone:** text block starts at y ≈ 330 px (never higher — profile name/IG UI), nothing in the right ~200 px at mid-height, all text above y ≈ 1560. Art and text never overlap.
- Closing line types on **word by word with the voice**, key words burgundy italic + hand-drawn underline; end card: ink logo, "Počni / *od sebe.*", LABORATORIJA OLUJIĆ.
- Hook frame (0–1.6 s, also the thumbnail/cover): the most intriguing image (e.g. the 4 polaroids with burgundy circles) + a question in Playfair ("Šta ne valja / *na ovim slikama?*"). Check the cover in 9:16, 4:5 (y 285–1635) and 3:4 (y 240–1680) crops — nothing may be cut.

## Pipeline (`scripts/`)
1. Voice: Whisper medium, `language='sr'`, word timestamps → fix misheard words by hand → `words.json` (`[word, start, end]`). If a replacement VO is sent, find its offset by envelope cross-correlation against the old one and shift it — **downmix stereo to mono first** (`pan=mono|c0=0.5*c0+0.5*c1`, then `adelay=…:all=1`), otherwise the delay hits one channel and the voice doubles.
2. Voice cleanup only if it sounds like a voice memo/room echo: WPE dereverb (`nara_wpe`, taps 14, delay 3) + `noisereduce` + gate/EQ/de-ess/compressor; clean recordings get only gentle EQ/compression; loudnorm −15 → final −14 LUFS.
3. Illustrations: Nano Banana Pro → `flat.py` (paper → white) → `fixred.py` (reds → #783B3B) → multiplied onto ivory in the page.
4. AI motion: compose a 9:16 start frame on ivory, upload (`media_upload` + curl PUT + `media_confirm`), Seedance 2.5 `omni_reference` + `start_image`, prompt "2D hand-drawn ink animation, keep exact drawing style…"; frames → `flatv.py` (paper flatten + burgundy fix), shown scaled from the bottom so the top caption zone stays free; soft radial mask for objects whose crop edge would show.
5. `comp.html?v=viral2` = the approved composition (deterministic `render(t)` / `renderV(t)`, modes also: ilustr, full, ref, video, pano). Render: `node renderv.js viral2 <frames_dir> 64` (Playwright, 4 workers, 30 fps).
6. Sound: `music_viral.py` (piano/strings bed, ticks, riser, boom on the turn) at gain 0.34 with sidechain ducking (music clearly audible but always below the voice); `sfx2.py` (shutter on photos, soft whooshes, bubble pops, page flurry, rewind, sand; circle "scribble" very quiet ~0.025). Mix + mux: `mix.sh <frames> <music> <gain> <out.mp4> <sfx.wav>` (video `-an`, audio separate, `-c:v copy`).
7. Verify: frame sheets at key times, caption safe zone, loudness (speech ≈ −17 dBFS RMS, music-only ≈ −22), no echo (envelope autocorrelation peak), thumbnail crops. Say clearly what was only checked by frames.

Assets: `assets/fonts/` (Playfair, Jost, Caveat woff2 + `fonts.css`), `assets/logo_ink.png` (logo recoloured to ink/taupe), `assets/likovi/`.
