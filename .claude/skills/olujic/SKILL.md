---
name: olujic
description: Edit Instagram reels and interview videos ONLY for Laboratorija Olujić (dental lab) in the client's approved styles — reel style (motion-graphics overlay, big keyword captions) and the "tirkizni" interview style (white hook overlay, editorial captions, bright gradient keywords, logo top-left). Use only when the request explicitly concerns Laboratorija Olujić / Olujić videos or raw footage from that client. Do NOT use for other clients (e.g. Activity školica sporta) or generic "u mom stilu" requests that do not mention Olujić.
---

# Olujić reel – house style & pipeline

**First step in every new session:** run `bash .claude/skills/olujic/scripts/setup_work.sh` — it copies the fonts (Playfair, Montserrat, Cormorant, Jost) and the logo from `assets/` to `/home/user/work/...`, the paths the overlay HTML files use. Python tools needed: ffmpeg, openai-whisper, scipy, numpy, gdown, pillow, opencv-python-headless==4.10.0.84; Playwright/Chromium is preinstalled.

The user speaks Serbian; reply in Serbian. Brand: **Laboratorija Olujić** (NOT "Lujić"; the tooth in the logo is the "O").
Logo for the end card: `scripts/logo_end.png` (colour logo, black text, transparent; end card background #F2F2F2 with dark ink text). Older white-outline logo `scripts/logo_crop.png`, tooth-only icon `scripts/logo_tooth.png`.
In overlay.html the end-card logo path is `../logo2_t.png`: copy `logo_end.png` there (or edit the path).
Brand colours: teal `#2FCFB8` (dark `#0F8F7E`, light `#A6F5E8`), lilac `#A48AD0`, pink `#EFA3BD` (dark `#C9567E`), ink `#1C2633`, cream `#FBF7F1`.
Fonts (Google Fonts, latin-ext for č ć š ž đ): **Playfair Display** italic 400–700 + 600 regular, **Montserrat** 500–800.
Download TTFs with an old user agent (`curl -A "Mozilla/4.0" "https://fonts.googleapis.com/css2?family=..."`) into `v2/fonts/` next to overlay.html.

## Approved look (the client signed off on v7)
- **Captions**: bottom, low (`#cap bottom:270px`, 200px during the CTA). Small words = Montserrat 600 ~52px, white, **no outline**, soft shadow only. Key word of a phrase = its own line, **huge Playfair italic 700** (≈1750/len px, max 175), white→light-teal gradient, blur+scale pop-in. Multi-word keywords are merged (e.g. "završni rad" in one line, same size). Soft dark gradient at the bottom of the frame for readability.
- **Cards**: cream, rounded 34px, dark ink text, italic accents, enter with back-ease + blur exit. Each card appears **exactly on the word** it belongs to — never sits alone before the sentence is spoken (whole sentence at once).
- **Camera**: use ONLY the frontal shot (talking to camera). Keep the cut points; where another angle would go, use a tighter frontal framing (A3 medium, zoom ~1.15–1.2; A2 punch-in ~1.32) so cuts still read as cuts.
- **Placement rule**: NOTHING above or over the head/face/mouth. All cards sit below the face (top ≈1060px, scaled 0.78), above the captions; CTA "Pišite mi" button on the laptop line (~1392px); illustrations (e.g. crown) small, lower right beside the stepper. No brand tag at the top. Check with gridded frames before rendering.
- **Story beats used** (adapt to new scripts): hook card; "classic route" loop Vi → Stomatolog → Tehničar with counter PROBA 1…∞, broken up with interlude scenes (Prepravka + gear, tooth travelling back, calendar "Opet proba +1"), loop card returns with red ✕; full-screen brand-gradient wipe + letter-by-letter "drugačije." on the key turn; 3-step stepper with checkmarks; chat bubbles; Venn circles "zajedno" + check; illustration pop-ups for objects mentioned (e.g. porcelain crown on "krune", placed lower right, off the face); iOS-style notification card ("Laboratorija Olujić · Nova poruka") + "Pišite mi" gradient button on the laptop line below the face; logo end card with circle reveal + shimmer + "Pišite nam · tu smo za vas".
- **Sound**: discreet synthesized SFX (pop, tick, bubble, whoosh, ding, shimmer, notification), ~19 dB below speech. Music optional: original upbeat pop-house ~118 BPM (`music2.py`), drop placed on the key turn, sidechain-ducked under speech, volume −6 dB. Always offer a no-music version (client may add trending audio in Instagram).
- Output: 1080×1920, 30 fps, H.264 CRF 18, AAC 192k, ≤ 60 s (speed-up up to 1.06× with atempo if needed), speech loudnorm −14 LUFS.

## Pipeline (scripts/)
1. Download sources (Google Drive: `drive.usercontent.google.com/download?id=ID&export=download&confirm=t`; list IDs with gdown `download_folder(..., skip_download=True)`).
2. Audio: extract 16 kHz mono; find camera offset by cross-correlation (check several windows for drift). Use the **lavalier track** (better SNR) for the whole video.
3. `transcribe.py`: Whisper medium, `language='sr'`, word timestamps, script text as initial prompt.
4. `build.py`: EDL of (start, end, shot A/A2/B, correct script text); cuts snapped to silence from the lav envelope (snap only inward; check quiet word endings by hand); main angle ~75 %, profile ~25 %, punch-in A2 on key lines; slow zoom drift via zoompan from the 4K source; writes `build/timeline.json` + clean `base.mp4` (+ blurred end-card background). Verify by re-transcribing the output.
5. `overlay.html` + `render.js`: deterministic `render(t)` per frame, rendered with Playwright (transparent PNGs, 4 parallel workers), timings looked up from spoken words (`T('word', after)`).
6. `dump.js` → `sfx_events.json`; `sfx.py` → `sfx.wav`; `music2.py` → music.
7. ffmpeg: overlay PNG sequence on base, mix speech + SFX (+ ducked music), alimiter 0.89.

## Network hosts this needs (Default environment)
drive.google.com, drive.usercontent.google.com, www.instagram.com, scontent-ord5-1/2.cdninstagram.com (reference reels via yt-dlp), openaipublic.azureedge.net (Whisper model), fonts.googleapis.com / fonts.gstatic.com.

## Interview style "tirkizni" (final approved Nov 2026: `olujic_deo1_v6`, `olujic_deo2_v12`)
For long talking-head interviews (sofa / window), split into separate reels. Scripts in `scripts/intervju/` (`overlay_editorial.html` = latest approved overlay).
- **Cut**: remove only pauses, stutters and retakes; every spoken sentence stays (if a sentence was said twice, keep the clean later take; drop a weak opening sentence if the client says it is "višak"). Verify by re-transcribing the cut. Audio strictly sequential, 15 ms edge fades, never cut inside a word. Gentle 0.4 s dissolves (`xfade`); zoom only discreetly (alternate 1.0 / 1.08, slow 0.012 drift). Never crop a tight close-up out of the raw — keep the normal framing.
- **Hook**: about 1–1.3 s, visible from frame 0 (works as the reel cover). White gradient overlay on the lower half, text low (`top:1330px`): thin "LABORATORIJA OLUJIĆ" small caps (Montserrat 700, 24 px, `#0F8F7E`, letter-spacing .34em) and below it a short title in **upright (not italic) Playfair 600 ~190 px with the brand gradient** `#0F8F7E→#2FCFB8→#7B5FB8→#C9567E`, split over lines with clear space between them (e.g. "IZVAN / OKVIRA"). Question variant: "Da li je svako **NE** loše za vas?". Under the hook only music — mute room tone/rustle.
- **Captions**: Cormorant Garamond 700, white, left-aligned bottom (`bottom:200px`) with a thin teal line above; words rise in on their own timestamps. Key words (novac, osmeh, protokoli, principi, struke, lekarima, sarađujem, pacijenti, poštovanje, razumevanje, timski duh, prijatno, ljudskost, poenta, srcem, poverenje…) end the phrase and sit alone on the last line in the **big colour font**: Playfair 600, a **bright, clearly coloured gradient** `#5FE8D2→#B5F5EC→#C4A9F7→#FFA6C6` drawn normally in the N layer (class `bg bright`), with the S layer (blurred dark copy) behind it for contrast. Do NOT use the exclusion blend for these: it goes dark on white clothes. Not all white — the gradient must stay visible.
- **Caption timing (important)**: each phrase starts exactly when its first word is spoken (`s − 0.15`). The big keyword appears **exactly when it is spoken** (`last.s − 0.05`, 0.3 s ease), never earlier. It holds ≥0.8 s after it is spoken; the next phrase may wait only for that hold — never let delays cascade. Check fast runs of keywords frame by frame.
- **Text never covers the face** — captions low (legs/lap height). If in doubt, lower.
- **Logo**: small colour logo (`logo2_t.png`, 190 px) top-left for the whole video; no chapter numbers or labels at the top. End card: light `#F2F5F5`, logo + "Prvo razumete. / *Tek onda odlučujete.*".
- **Elements**: the client ended with a clean look — **no boxes or line-art in the final cut** (the "Pristup sa srcem" heart card, laurel wreath, tooth→heart and white full-screen value cards were all removed at the end). Only keep a small number of white "second screen" cutaways if already approved (deo1: "mnogo koraka", "Ne."). Client photos: full-screen, slow cosine pan, show only the people meant to be seen, **max 2 s including fades**, placed on the matching words (e.g. "taj timski duh"). If proposing a new visual, send a still mock-up first and wait for approval; purple from the logo is `#9B88C2`.
- **Sound**: music = `music4.py` (original uplifting piano/strings ~92 BPM) at −12 dB (or −6 dB with sidechain ducking); soft "ka-ching" (`sfx.py kaching`) on "novac", quiet whooshes on cutaways.
- **Render rule**: always render video (`-an`) and audio separately and mux with `-c:v copy -shortest` — a single ffmpeg graph with PNG sequences + audio drifts out of lip sync.

## Instagram carousels (approved Nov 2026: `olujic/karusel_kruna`, `olujic/karusel_tihe_promene`, `olujic/karusel_najskuplji_zubi`)
- Style: cream paper slides (#F3ECE2 + paper grain), one continuous graphite pencil line running across all slides, Cormorant Garamond (300 display, italic accent) + Jost (spaced caps labels, 300 body), espresso #2E1A12 slide with copper #D2AE95 text for questions/quotes, bordo #5C1A1B only for details (dots, big numeral). Photos only crown/sand (`pozadine/01-okluzalni-pejzaz.png`, `pozadine/koncepti/01-okluzalni-pejzaz.png`) in full-bleed or arch frames. The client rejected ceramic vessels/objects as backgrounds ("nemaju smisla").
- Audience is older: body text Jost 400 ≈45px in dark ink #43342A, headlines ≥ 90px; small caps labels 26px.
- **Never put page numbers or numbered labels anywhere** (no "01 — 08", no "01 · Naslov") — in any deliverable.
- Small illustrations are drawn on the graphite line: dots growing in size ("sitnicu po sitnicu"), labelled points (Danas → Sutra), rising sun on the line (juče → danas).
- Headline typography (client's own inspiration, font = Playfair Display 400 + italic): all-serif statements — upright Playfair lines, the key phrase in larger italic (accent colour), then upright continuation, closed by a short thin rule. Avoid sans paragraphs in headline blocks.
- Second palette for service/info posts: white + light teal #A6F5E8 / dark teal #0F8F7E + light lilac / #6E54A8, tooth from the logo as a marker on every slide (`olujic/karusel_smestaj`).
- CTA: wide bordo pill button "Pišite mi" (Jost 300 light caps + thin arrow) with a bordo italic tagline under it.
- Source: `olujic/karusel_tihe_promene/izvor/karusel3.html` (render with `render3.js`, Playwright, 1080×1350).

## Profile palette (from Dec 2026 — the permanent look of the Olujić profile)
Ivory `#F5F2EC` (background) · Warm Beige `#D6CFC4` · Taupe `#A39A90` · Charcoal `#41403E` (text) · Soft Black `#171717` (ink/lines) · Burgundy `#783B3B` (single accent: key word, underline, sun, sign). Use this palette for new Olujić posts, stories and reels unless the client asks for the teal/lilac service palette.

## Fonts (profile)
- **Playfair Display** — headlines, captions, closing lines: 400/500 upright, key words in *italic* burgundy; big emotional words 120–150 px.
- **Jost** 500 — small spaced caps labels (letter-spacing ~.4em), e.g. "LABORATORIJA OLUJIĆ".
- **Caveat** 700 — handwritten details only (years on polaroids/signposts, thought bubbles).
- Woff2 files + `fonts.css`: `.claude/skills/olujic-animirani/assets/fonts/`. Older carousels also used Cormorant Garamond (keep it only when editing those).
- Older audience: body text ≥ 45 px, never thin grey text on ivory.

## ANIMIRANI segment
Animated stick-figure reels have their own skill: `olujic-animirani`.

## Patient testimonial (Dec 2026, `olujic/testimonial_ljiljana/`)
- **iPhone footage is HDR (HLG, bt2020, 10-bit)**: tonemap to SDR (`zscale … tonemap=hable … bt709`, see `izvor/cut.py`) — without it colours look washed/"HDR". Keep original colours, no extra grading. Keep the greeting at the start if the client wants it.
- Background blur: MediaPipe selfie_multiclass mask, blue dental chair kept sharp, **mild** blur (Gaussian σ≈7) — `izvor/blurbg.py`. Use the original colour logo.
- Music for testimonials: **energetic, inspirational** (`izvor/music_energy.py`, ~112 BPM major), not the sad animated-reel bed; music ≈6 dB under speech, SFX below music.
- Phone footage is portrait with rotation metadata (1920×1080 + rotate −90) — ffmpeg auto-rotates to 1080×1920; only audio track 0 is usable.
- Use Whisper **large-v3** for these (medium mis-hears patient speech). Cut: drop the interviewer's filler ("Dobro.") and greetings, remove every pause > 0.3 s by an energy VAD (patient is far from the mic: threshold ≈ −41.5 dBFS on 10 ms frames, pad −0.08/+0.12 s), cut each segment to its own file and concat (a single big trim graph runs out of memory).
- Look in the new profile palette: gentle grade (saturation .88–.9, slightly warm), ink logo top-left, hook = ivory gradient over the lower half + Jost burgundy label + Playfair title with burgundy italic line; captions Playfair 56 px white + key word big ivory italic with a burgundy underline, soft dark gradient at the bottom, caption block bottom:250px (face is ~500–900 px); end card ivory "Da vas čujemo. / *I razumemo.*". Viral cut: punch-in cycle 1.0/1.16/1.0/1.28, ×1.06 speed, 1–3-word centred chunks, pop only on key words, burgundy "Pišite mi" pill.
- Mix: speech loudnorm, music ≈ −23 dB on the end card (≈5–6 dB under speech) with sidechain ducking, SFX quieter than music (`izvor/mixv.sh`).

## Rules for ALL Olujić videos (client, Dec 2026 — override older notes above)
- **Safe zone, strictly**: every word, key word, logo and label must be fully visible in the normal 4:5 feed crop (y 285–1635 on 1080×1920) and the 3:4 profile grid (y 240–1680). Keep all content inside x 90–990 and y ~310–1600. Logo: left 90, top ~318, ~150 px wide. Captions sit in a box at top 1365, height 235.
- **Long key words never run off the screen**: auto-fit the font to ≤820 px width and break multi-word punchlines onto 2 balanced lines ("automatski / odgovor", "od početka / do kraja."). Check stills with the crop lines drawn before delivery.
- **Not everything pops**: normal chunks fade up softly (opacity + 12 px rise + blur clearing); key words rotate between three elegant entrances: a soft scale-in, a letter-spacing/blur settle, and a left-to-right wipe. No pop SFX by default.
- **Brand colours in captions**: soft ivory (#F5F2EC) gradient over the bottom part, normal words Soft Black #171717 (Playfair 500, ~88 px), key words Burgundy #783B3B italic 600 (~120 px max) with a thin burgundy line. Template: `olujic/testimonial_marina/izvor/overlay_safe.html`.
- **Music: a different track for every reel**. Never reuse a previous bed. Generate it on Higgsfield (`elevenlabs_music_v2_5`, force_instrumental, duration = video length + ~2 s, ≈6.5 credits for 45 s). Tell the client the cost. For testimonials, prompt for an inspirational, warm, calm background with low dynamics. Loudnorm the track to about −29 LUFS, mix it under the speech (−15 LUFS) with a sidechain duck, final −14 LUFS. Always also deliver a no-music version.
- **Testimonial thumbnails**: strong punch-in on the patient (≈2× crop, smiling, eyes open, face in the upper middle), the ivory gradient at the bottom, the small label "Ime · pacijentkinja Laboratorije Olujić", and a Playfair title with a burgundy italic part. All of it inside x 90–990 and the 4:5 crop.

## Testimonial caption style from the client's references (Irena / Anja reels, Dec 2026 — overrides the caption colours above)
- The client gives their own edit (cuts and music are final). Add only captions, logo and graphics, never change the frames or the audio (`-c:a copy`).
- **Main caption text is WHITE** (Jost 600, ~80 px, soft dark shadow), 1–3 words at a time, centred low (box top 1350, height 250, inside x 90–990). Highlighted words: bordo #783B3B is allowed, but on dark clothes use white bold key words with a thick bordo underline instead (bordo text on black is unreadable). Never put a background or pill behind words.
- Bottom: a **soft** ivory haze (max ~0.4) plus a gentle masked blur of the lower frame (gblur σ7, ramp from y 1180 to 1380). No hard white band.
- Name intro (first ~2.7 s): a blurred, lightly tinted strip across the lap (y 1170–1440, fading to the right), white Playfair caps name, white italic "pacijentkinja/pacijent Laboratorije Olujić", short bordo line.
- Statement titles 2–4 times (italic Playfair intro + Jost 800 caps word + bordo underline) replace the caption for that phrase and sit in the caption zone.
- Small graphics: white rounded cards (Instagram profile, chat bubbles, checklist, tooth shade chips, "Prvi dolazak" card) and bordo icons (check, heart, sparkles). **Never over the face**: run face detection on the edit and keep every graphic ≥60 px below the lowest chin in its time window.
- End: last ~0.7–1 s blurred, ivory veil, logo + "DA VAS ČUJEMO / *i razumemo.*" + "Pišite nam · tu smo za vas".
- Templates: `olujic/testimonial_marina/izvor/overlay_referenca.html`, `olujic/testimonial_dusan/izvor/dusan.html` (+ maskB/maskN), thumbnails `olujic/testimonial_dusan/izvor/thumbnail.html` (close-up ~1.75–2×, blurred lower part, white italic + white caps title, bordo line, measured to stay ≤ x 990).
- **Caption timing**: never spread words evenly across a phrase. Each word must appear exactly when it is spoken: run `scripts/align_captions.py overlay.html transcript.json video.mp4`. It aligns the corrected caption words to the Whisper word timestamps and refines each start to the speech onset (300–3400 Hz energy). Afterwards fix any badly interpolated key word by hand. Do not show captions under the name intro; drop a greeting that is already over by then.
