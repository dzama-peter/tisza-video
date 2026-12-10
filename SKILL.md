---
name: tisza-video
description: TISZA-frakció video editing house rules — cutting MPs' parliament speeches into vertical Reels/Shorts, and making creative videos for MPs (talking to camera, constituency events and visits, explainers with motion graphics, street interviews, trend and meme formats, or any scripted video with an editorial guide) with brand-correct captions, logo, name insert, graphics, music, sound and the official outro, plus the Hungarian post copy. Use this whenever the user wants to edit, cut, caption, subtitle, brand, render or review a video for TISZA, the Tisza-frakció, a TISZA MP (képviselő), a parliament speech (felszólalás), a constituency video, an explainer, a script to shoot or edit, or a Reel/short/story for a political Facebook or Instagram page in this brand — even if they only say "make reels from this speech", "cut this into shorts", "add the logo and outro" or "write the post for this clip". Works together with the hyperframes skill (it supplies the how; this supplies the brand and editorial rules).
---

# TISZA-frakció video editing

§0–§10 apply to every video; parliament speeches follow them as written, and creative videos follow §11 on top of them. These rules come from the TISZA-frakció brandbook (*Tartalomkészítő képzés*) and from the corrections the communications team made on real reels. Where the brandbook and the team's later instructions differ, the team's instructions win (they are marked "team decision").

The video craft itself (compositions, timelines, rendering, checks) follows the **hyperframes** skill. Load it first; this skill tells you what the result must look like and how to judge it.

## 0. Before you cut anything

1. **Transcribe with word timings** (Hungarian, `large-v3` class model; whisper `language="hu"`). Read the transcript before planning: whisper gets Hungarian wrong in predictable ways (`fogamzáskátlás` → *fogamzásgátlás*, `függön` → *függjön*, names). Re-transcribe doubtful 3–4 s slices with a bigger beam to settle them. Spell people's names from an official source (parlament.hu), never from the transcript.
2. **Check the brief against what was actually said.** Briefs are often written from memory and quote sentences, triads or numbers that are not in the speech. Never put words in the speaker's mouth — not in captions, cards or post copy. If the brief's line does not exist, use the real line and tell the user what changed and why.
3. **Ask once for what you cannot know**: the speaker's exact name and title for the insert (the user often sends it as "Name - Title"; use their title as given — it may be a committee, a ministry or Miniszterelnök, not always *Országgyűlési képviselő*), and anything the brief leaves to "send me later".
4. **Normalise the source before editing:** convert it once to constant frame rate at the source's own rate (usually 25 fps for the parliament feed; don't convert 25 → 30, it judders) with short GOPs, so seeking in the composition is frame-exact. Stabilise handheld footage (e.g. ffmpeg `vidstab`) when it shakes.
5. **Always show a preview and wait for the user's OK before the final render** (snapshots or a low-res draft with the cut list and timings). The user listens first and returns timestamped notes.
6. **Audible cue (earshot plugin, when installed):** the user may be away while things run. Play one cue when a preview is ready for their OK and one when a final render is handed over: load the `earshot` skill and take the "Base directory" it shows (not the folder named in its text), then run `python "<base>/scripts/play.py" notification </dev/null` (preview) or the same with `task-completed` (render). Keep the `</dev/null`: the script reads stdin. It follows their earshot settings, so don't pass `--test` or change its config. Skip silently if earshot is absent. Its sounds are interface signals: never put them in a video.

## 1. Editorial rules

- **Cut ceremonial openers** ("Tisztelt Ház!", "Tisztelt Elnök Asszony!"). The parliament setting comes across through the footage and the name insert.
- **Open on the strongest sentence.** If the punchline comes later, open with it (whole sentence, or the strongest clause of it), then play the full passage. Only reorder whole sentences; never change what a sentence means.
- **End where the user says the thought ends** — on the last word of the closing sentence, then straight into the outro transition. Don't pad with "just in case" footage. When the user pastes a passage to include ("ez a teljes bekezdés legyen benne"), include all of it, word for word as spoken.
- **Never clip a word.** This is the correction the team makes most often (clips 0.1–1.5 s short at the end, or a previous word's tail left at the start). Whisper's word timings are not cut points: its word ends are often 0.3–1 s early. Every cut edge must sit in real silence, found from the audio — `scripts/edges.py` snaps whisper times to the nearest quiet run (RMS < −45 dBFS for ≥ 150 ms) and leaves ~0.25 s of room after the last word. If there is no silence (speech runs on), pad generously and cut in the quietest 10 ms, never mid-syllable. Listen to every edge before the preview, and re-check edges after any change to the cut.
- **Filler and false starts** ("öö", restarts, coughs, dead air at the start) are cut out, also in parliament speeches.
- **Topic changes need a bridge.** When the reel jumps to a new thought or passage, mark it with a short animation (a card, a wipe, a punch-in) and a sound effect so it doesn't feel abrupt.
- **One message per reel.** 12–45 s of speech; the brandbook allows up to 90 s but shorter is better.
- **Numbers need a source on screen** (KSH, NNGYK, Eurostat, NVI/valasztas.hu + year). **Search the web for the concrete official source first** and put it on screen (team decision). Only if none can be found: tell the user, mark it as "a felszólalásban idézett adat", and don't build an infographic around it. Never invent or round a statistic to make it punchier.
- **Quote cards** use a short real quote taken word for word from the source the user names (a speech, a post), with the source credited.
- **Opponents and other MPs:** show names and parties only as the speaker says them, spelled from an official source; any claim about an opponent shown on a card needs an on-screen source.
- **Real people in the footage:** no real party posters or campaign material (use a neutral mock-up). No graphic may point at, label or sit on a person visible in the footage — a "LUXUS" price tag next to an MP's face reads as an accusation against *him*. Put such graphics on a solid navy panel attached to their word (see §4).

## 2. Brand system

| Element | Rule |
|---|---|
| Typeface | **Poppins** (team decision; the brandbook says Work Sans — use Poppins unless told otherwise) |
| Dark background | `#0E163D` (navy) |
| Highlight | `#88E8FF` (cyan) — one highlighted word per sentence |
| Secondary blue | `#253BA3` |
| Light grey / grey | `#EDEDED`, `#D7D6D4` |
| Red | `#ED4551` — **bad, harmful, wrong**: strike-through lines, things marked as harm (windows turning red on "traumatikus"), a caption highlight on a negative word. Never decorative, never large areas |
| Green | `#24B573` — **good, positive** (or cyan; the editor picks per case) |
| Fidesz | the word FIDESZ in captions is coloured Fidesz orange `#FD8100` (team decision) |

**Colour follows meaning:** red = bad or harmful, green or cyan = good or positive, cyan = neutral key word. This applies to caption highlights, panels and animated details alike.

Logo, two official variants (team decision): `assets/tisza-frakcio-logo-vertical-blue.png` (navy text) for light footage, `assets/tisza-frakcio-logo-vertical-grey.png` (light grey/white text) for dark footage. **One variant per video, start to end** — pick the one that reads best over most of the clip; never switch mid-video. If the user names a variant ("use the white logo"), use it. Don't recolour, redraw, stretch or duplicate them.

## 3. Captions (subtitles)

- Poppins 800, **ALL CAPS**, white, **no outline**; legibility comes from a black text-shadow tuned so it doesn't clip (e.g. `0 3px 0 rgba(0,0,0,.55), 0 4px 18px rgba(0,0,0,.85), 0 0 3px rgba(0,0,0,.9)`).
- **Centred**, in the middle band of the frame: top edge at y≈1010 on 1080×1920, below the speaker's face, above the platform UI.
- **Max 2 lines**, about 3–5 words and **≤ 20 characters per line** (Hungarian words are long; cut the line, then shrink to fit 840 px, min ~46 px). Never leave a single word alone on a caption — let it borrow the previous word.
- **One highlighted word per sentence** (the word that carries the meaning), coloured by meaning: cyan `#88E8FF` by default, red `#ED4551` for a bad/harmful word, green `#24B573` or cyan for a good one. The user may ask for more in a list sentence ("megelőzés, ellátás, méltóság") — follow them.
- Break at sentence ends and pauses ≥ 150 ms; one group on screen at a time; no overlap between consecutive groups.
- Hide captions while a full-screen text card shows the same words.

## 4. Graphics and layout (1080×1920)

| Zone | y range | Use |
|---|---|---|
| Platform UI | 0–168 | nothing |
| Logo | top-left, x 64, y 184, ~130 px tall | logo only |
| Face | ≈ 270–735 (check per clip) | keep clear; never cover the face |
| Graphic panels | ≈ 740–1000 | cards, data, chains, stamps (on the chest) |
| Captions | ≈ 1010–1180 | subtitles |
| Name insert | left, just below captions (y≈1192) | name + title |

- **Logo:** placed over the video *as is* — no white plate, no backing (team decision). Hide it while a full-screen graphic is up (it disappears on navy), show it again when the speaker is back. Not shown over the outro (the outro has its own).
- **Name insert:** only for the MP whose speech or video it is (name and title from the job); never label other people who appear or are mentioned. Left-aligned (brandbook: titles left, not centred), navy `#0E163D` box with a cyan `#88E8FF` bar on the left; name Poppins 700 white, title Poppins 400 cyan, e.g. *Dr. Virágh Gabriella / Országgyűlési képviselő*. Show it **once, early** (after the hook, ~3–9 s). **No name insert at the end** (team decision).
- **Panels:** navy, radius ~28, one message each, readable on a phone in 3 seconds. Enter with a short ease-out (0.3–0.45 s), leave faster.
- **Cover / frame 0** (it is the thumbnail): the speaker is on screen with the hook text **above their head**, between the UI zone and the top of the head (y≈200–330, clear of the logo), Poppins 800 caps, max ~7 words, one coloured word. Readable on the first frame, never a fade from black.
- **The hook must hit hard, visually and in sound:** the hook line big and central (it may be larger than the cover band), animated in and out with energy, with a sound effect on its entrance or exit. A small static title is not a hook. Changing the cover must not shift the cut: picture and sound stay frame-locked to the source.
- **Full-screen cards** (key quote, key number): navy background, big Poppins 800, one coloured word. Hide the logo while they show.
- Recurring motifs that worked: a stamped word struck through in red ("JELSZÓ"); icon cards struck through with one red line ("hol született / mennyit keres / hol él" — conditions that shouldn't matter); a chain of linked pills turning cyan; a poster tearing away to reveal results; a counter-animated data card with its source; a building whose windows light cyan, then turn red on the negative word.
- **Footage:** keep the parliament feed as it is, wide chamber shots included; don't punch into them.
- **B-roll / stock:** allowed when needed, but **ask the user first**. Sources: Pexels or Pixabay video (free licence), or footage public institutions publish for reuse (parliament, ministries, hospitals). AI-generated images or B-roll only with the user's OK for each use. Otherwise use a drawn brand illustration. Health topics stay calm, never graphic.

## 5. Cuts and transitions

- **No frozen frames, no lingering tail.** The picture lasts as long as the sound: after the (silence-snapped) end of the last word, a panel in the outro's own gradient (`#172641 → #253c58 → #31546f`) with a thin `#88E8FF` leading edge wipes up in ~0.55 s (power3.inOut); the shot keeps playing at normal speed under it (tail ≈ 0.6 s). The outro starts under the panel, so the colours match. One soft whoosh, quiet, on the wipe.
- **No slow-motion tails showing gestures or a moving mouth** (team decision): a muted slow-mo of the speaker gesturing or starting the next sentence looks like they were cut off. If the footage after the last word shows that, take the tail frames from a pause in the same camera shot, or start the wipe earlier.
- **No gaps between clips.** Reordered segments must butt together with no empty time between them — a gap shows the navy background as a "random blue flash". Check every seam for single off-frames.
- **Fixed framing per camera shot.** The vertical crop stays fixed within a shot (one crop position per shot, centred on the speaker's range); a crop that tracks frame by frame makes the picture "slide" and stutter.
- **Reordered sentences from the same camera shot** make a jump cut: make it deliberate with a ~12% punch-in on the face for the later part (keep the same zoom through the tail).
- Make sure the source footage after the last word has no camera cut inside the tail window (scene-detect it).
- Close every reel with the **official outro** (vertical, 4.5 s). It is bundled as H.264 in `assets/outro-25fps.mp4` and `assets/outro-30fps.mp4`; use the one matching the source frame rate (`build.py` picks it automatically). Only for another frame rate or a new packshot, convert `FRAKCIO_PACKSHOT_allo_*.mov` (ProRes) to H.264 and put it in `<job>/work/outro.mp4`. Don't trim or alter it.

## 6. Sound

- **Speech:** always light noise reduction (gentle denoise + 80 Hz high-pass, the voice must not sound processed), then normalised to about −14 LUFS. No music under the first words if the brief asks for room tone.
- **Music:** a bed that runs **the whole video**, quiet in the background (≈ −30 LUFS, roughly 16 LU under the speech; if in doubt, quieter — "the music is loud" is a common note), **3 s fade in, 3.5 s fade out** ending with the outro. It must be **trendy and interesting**, in the style of popular short-form content, with tempo — not sleepy library music, not triumphant when the topic is a problem. Match the emotion of the reel: angry and disappointed for a scandal, sad and foreboding for a harm, a driving pulse for data/critique, warm and hopeful for family, tender for birth/health. Say which track and why, and that you haven't listened.
- **Sources:** anywhere, as long as it is free to use, used under fair use, or in Meta's Sound Collection (team decision). **Don't default to Kevin MacLeod** — the team finds it dated; search Pixabay Music first (trending/popular, no credit needed), then Freesound CC0, Jamendo / Openverse CC BY, Incompetech last. Avoid NC licences and BBC Sound Effects. Hungary and the EU have no US-style fair use, so when a track relies on fair use, tell the user Facebook may mute or remove the video.
- **Effects:** trendy, short-form-style effects. One "signature" effect per reel (it may repeat on its action: a soft click per card, a stamp thump per chain link, register + paper tear on a price tag, a referee's whistle on a "parlament nem lelátó" card, a deep whomp as the picture greys out, ticks on a counter), plus the transition whoosh and a hit on the hook and on topic changes. Health topics: fewer effects, never comic.
- **Finding a new sound:** use the bundled effects first. For anything else, search Openverse with `scripts/sound_search.py` (CC0; add `--by` for CC BY, which owes a credit in the first comment, §9; `--music --by` for tracks, one mood word at a time). `search` only lists; show the user the picks with title, licence, length and page link, and `get` the ones they approve into `<job>/work/`, where `build.py` finds them by file name. Search words describe the sound only, never a person, party or topic from the job. A result marked *preview* is a lossy copy: fine for the draft; for the final, ask the user to download the original from its page or to accept the preview. Openverse is one source among those above; it does not replace them.
- **sfxwright plugin (when installed):** load the `sfxwright` skill for making and checking effects; `SFX` below is its script. It can synthesise clicks, whooshes and impacts with no download or licence question (`SFX synth list`), and edit without losing provenance (`SFX edit`, never copy or rename by hand). Per job, in `<job>/work/`: `SFX init sounds.json --project NAME --use video --commercial yes`, then `SFX add` and `SFX register` for each new or downloaded sound; run `SFX check` on the files and `SFX ship sounds.json` before the final render. Fix anything BLOCKED. `attribution_owed` says which sounds owe a credit; write that credit from the file's `.source.json` (title, author, licence version and link) in §9's form, not from the `ship` line. The bundled `assets/sfx/` files and Pixabay or Meta tracks have no record there: leave them out of the list, never invent a licence for them, and say `ship` did not cover them.
- **Without the plugin** (claude.ai chats): `sound_search.py` still works and writes `<file>.source.json` where it has network; without network, use the bundled effects and tell the user.
- **Final mix:** two-pass loudnorm of the finished file to **−14 LUFS integrated, true peak ≤ −1 dBTP**, video stream copied.

## 7. Hungarian typography (screen and post)

- Quotes: „…” (never "…" or «…»).
- Numbers: space for thousands (71 933, a non-breaking space), decimal comma (25,7%), currency after the number (100 000 Ft).
- Dates: 2023. január; 2025. november 18.
- No widows on cards: keep short words (a, az, és, hogy, nem) on the same line as the next word.

## 8. AI use

- Never clone or generate the MP's voice, face or words.
- AI is fine for transcripts, drafting post copy and upscaling/sharpening low-res footage; a human checks transcripts and copy.
- AI images or B-roll only with the user's OK per use (see §4).

## 9. Post copy (Hungarian)

- One or two short paragraphs, **at most ~80 words**; the first sentence is an attention-grabbing hook, concrete, and says what the post is about. Break it into short paragraphs. One claim per post. Natural spoken language in the MP's own voice. Re-check every word against the audio (e.g. *szólították*, not *szorították*).
- **No emojis, no hashtags, no ALL CAPS** in the post text (brandbook).
- Only words the speaker actually said, or a faithful paraphrase. Add local relevance when there is any.
- Credits for CC BY music/effects go in the **first comment**, with the file's actual licence version (it is not always 4.0): `Zene: „Title” – Kevin MacLeod (incompetech.com), CC BY 4.0, creativecommons.org/licenses/by/4.0/`.
- Flag anything to verify before posting (sources, names, numbers) next to the copy.

## 10. Delivery and checks

- Deliver **9:16 only**: 1080×1920 at the source frame rate (25 fps for the parliament feed, else 30 fps), delivery quality; then normalise (§6); file names `N_short_topic.mp4` in a `kesz/` folder. Encode only the reels themselves, never a full-length vertical master of the whole speech.
- **Render one reel at a time** and hand each over as soon as it is checked, so the first ones are usable while the rest render. Keep superseded versions in `kesz/_v1/` until the new ones pass.
- If asked to upload to Google Drive: one folder per job; when a file is corrected, replace it there, don't add a second copy.
- With each video, an **.srt** subtitle file (`N_short_topic.srt`) with the same text as on screen (ALL CAPS) and the same timing.
- Always: noise reduction and loudness normalisation on every delivered file.
- Before saying it's done: `hyperframes check` with no errors; snapshots of every graphic moment, the logo hide/show, the name insert, and the end transition; scan the final file for frozen/repeated frames, single-frame jumps (stutter, blue flashes) and silent gaps; check audio–video sync at the start, middle and end against the source; listen to the last 0.5 s of every clip (no clipped word); measure loudness and true peak; report the numbers.
- Review a seam you changed frame by frame (just before / just after), not only at round timestamps.

## 11. Creative videos

Talking to camera, constituency events and visits, explainers, street interviews, trend and meme formats, and any video that comes with a full script and editorial guide.

**What stays the same:** the brand system (§2), captions (§3), logo and name insert (§4), the outro and its wipe (§5), sound quality and licensing (§6), typography (§7), AI rules (§8), post copy (§9) and delivery (§10). Truthfulness stays too: no invented quotes or numbers, sources on screen, opponents named correctly.

**What is freer:** pacing, layout, graphics, music energy and the number of sound effects. Graphics may sit anywhere outside the face and the platform UI zones; cuts every 1–3 s are fine; music may be upbeat or trending; effects may follow every visible action, still gentler on health and social topics.

**A script or editorial guide is the brief.** Follow it shot by shot. Where it conflicts with these rules (brand colours, unsourced numbers, an unlicensed track), say so and propose the closest compliant version instead of silently changing it.

**Story (brandbook „szendvicskommunikáció”):** problem or legacy → what we do → the positive goal people will feel, and always what it means locally (the town, the constituency, the people there). Hook in the first 1–2 seconds; end on the positive goal, never on the problem.

**Trends and memes:** welcome, and the more topical the better: trending formats, meme structures, trending sounds, a light or humorous tone. Keep it truthful and on brand: no fabricated quotes, no edited or AI-generated faces or voices of real people (§8), and any claim about an opponent sourced. Use trending sounds from Meta's Sound Collection in the app or with a free licence (§6), and say which.

**People on camera:** filming residents needs their agreement; show their names only if they agreed. Children only with a parent's consent; ask the user if unsure.

**By type:**

- **Talking to camera:** the first sentence is the hook. Cut out pauses, false starts and filler words with jump cuts, and hide them by alternating framing (100% / ~112% punch-in on emphasis). Captions on every word. Name insert once, early.
- **Local event or visit:** open on the result or the place, not on arrivals. A location card (place, date in Hungarian format) early on. B-roll cut on the sentence; the MP's voice or a short to-camera line carries the story.
- **Explainer:** one idea per card, one number per card with its source. Voiceover only in the MP's real voice (never AI). Results may close on the brand line „Vállaltuk. Teljesítjük.” when it fits.
- **Street or interview:** the MP's question can appear as a short text card; residents' answers are captioned like speech, with a dash (–) marking a change of speaker. Keep the residents' words as said.

Length: as short as the message allows, at most 90 seconds (brandbook).

## Bundled files

Pipeline: copy `scripts/*.py` into `<job>/work/`, then `make_vertical.py` → `build.py <id>` → `hyperframes check` + snapshots → preview to the user → `hyperframes render --quality delivery -o renders/delivery.mp4` → `finalize.py`, one reel at a time.

- `scripts/make_vertical.py` — 16:9 feed → 1080×1920 with one fixed crop per camera shot, source frame rate kept; `--detect` lists camera cuts to start `shots.json` from.
- `scripts/build.py` — the reel generator: `job.json` (name, title, logo variant, whisper fixes) + transcript + `reels.json` (segments, highlights, sfx, music, logo-off windows, zoom, `tail_src`) → one HyperFrames project per reel (captions without widows, insert, one logo variant, gapless frame-aligned cuts snapped to silence, normal-speed tail under the wipe, outro, music bed, `data-fps` = source fps) plus `captions.srt` and `timing.json` with the final cuts. Read its docstring.
- `scripts/edges.py` — snaps whisper start/end times to real silence in the audio (§1 "Never clip a word"); `build.py` uses it, and it runs alone from the command line for spot checks.
- `scripts/finalize.py` — two-pass −14 LUFS / −1 dBTP normalisation into `kesz/`, with a limiter that lowers its ceiling until the AAC file measures ≤ −1 dBTP.
- `references/example-reels.json` and `references/example-gfx/` — the six reels' specs and graphics layers as worked examples (stamp + red strike, struck-out icon cards, chain, poster tear + data cards, hospital windows, price tag on a panel).
- `scripts/sound_search.py` — Openverse search and download with the licence recorded beside the file (§6). Read its docstring.
- `assets/tisza-frakcio-logo-vertical-blue.png`, `assets/tisza-frakcio-logo-vertical-grey.png` — the logo for light / dark footage.
- `assets/outro-25fps.mp4`, `assets/outro-30fps.mp4` — the official outro, H.264 1080×1920.
- `assets/sfx/` — the team's recurring effects: `whoosh.mp3` (transition into the outro), `click-soft.mp3`, `pop.mp3`, `stamp.mp3`, `riser.mp3`, `bassdrop.mp3`, `whimpact.mp3`, `sfx_002/005/006/009/010.mp3`. Refer to them by file name in `reels.json`; `build.py` takes any file it doesn't find in `<job>/work/` from `~/.claude/skills/tisza-video/assets/` (logo, outro, sfx, music), so don't copy them into each job. A file of the same name in `<job>/work/` overrides the bundled one.
