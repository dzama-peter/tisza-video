---
name: tisza-video
description: TISZA-frakció video house rules — cut MPs' parliament speeches into vertical Reels/Shorts and make creative videos for MPs (talking to camera, constituency visits, explainers with motion graphics, street interviews, trend/meme formats) with brand-correct captions, logo, name insert, graphics, music, sound, official outro and Hungarian post copy. Also scripts high-retention reels from a long video (moment scoring, hooks, beat sheets, growth levers). Use whenever the user wants to edit, cut, caption, brand, script, render or review a video for TISZA, the Tisza-frakció or a TISZA MP, a parliament speech (felszólalás), an explainer, or a Reel/short for a political Facebook/Instagram page in this brand, even if they only say "make reels from this speech", "cut this into shorts" or "add the logo and outro". Works with the hyperframes skill.
---

# TISZA-frakció video editing

§0–§10 (with §0A on scripting from content and §4A on motion craft) apply to every video; parliament speeches follow them as written, and creative videos follow §11 on top of them. These rules come from the TISZA-frakció brandbook (*Tartalomkészítő képzés*) and from the corrections the communications team made on real reels. Where the brandbook and the team's later instructions differ, the team's instructions win (they are marked "team decision").

The video craft itself (compositions, timelines, rendering, checks) follows the **hyperframes** skill. Load it first; this skill tells you what the result must look like and how to judge it.

## Setup (first use on a computer)

Before the first job, offer the recommended plugins (see "Recommended plugins") and run `powershell -ExecutionPolicy Bypass -File "<skill base directory>/setup.ps1" -Check`. If anything is `MISSING`, show the user the list and the download size, and run it again without `-Check` only after they agree. Restart the session if it installed the HyperFrames skills. Transcribe and run every script in `scripts/` with `~/.venvs/tisza-video/Scripts/python.exe`. Windows only: elsewhere install the same items by hand.

## 0. Before you cut anything

1. **Transcribe with word timings** (Hungarian, `large-v3` class model; whisper `language="hu"`). Read the transcript before planning: whisper gets Hungarian wrong in predictable ways (`fogamzáskátlás` → *fogamzásgátlás*, `függön` → *függjön*, names). Re-transcribe doubtful 3–4 s slices with a bigger beam to settle them. Spell people's names from an official source (parlament.hu), never from the transcript.
2. **Check the brief against what was actually said.** Briefs are often written from memory and quote sentences, triads or numbers that are not in the speech. Never put words in the speaker's mouth — not in captions, cards or post copy. If the brief's line does not exist, use the real line and tell the user what changed and why.
3. **Ask once for what you cannot know**: the speaker's exact name and title for the insert (the user often sends it as "Name - Title"; use their title as given — it may be a committee, a ministry or Miniszterelnök, not always *Országgyűlési képviselő*), and anything the brief leaves to "send me later".
4. **Normalise the source before editing:** convert it once to constant frame rate at the source's own rate (usually 25 fps for the parliament feed; don't convert 25 → 30, it judders) with short GOPs, so seeking in the composition is frame-exact. Stabilise handheld footage (e.g. ffmpeg `vidstab`) when it shakes.
5. **Plan the visuals before building anything**, from the approved script's beat sheet (§0A). Next to the cut list, write the graphics-per-beat table: one row per sentence or 2–3 s, with the visual that carries it (kinetic text, number counter, drawn chart, route/timeline, icon, stamp, map, split-screen, footage punch-in) and its sound. A new visual or visual change at least every 3 s; no row says "caption only" twice in a row. Before hand-building a transition, title, chart, map or kinetic-type effect, search the **hyperframes-registry** skill for a ready-made block and adapt it to the brand (§4A). Load `media-use` for icons, cut-outs and generated stills.
6. **Always show a preview and wait for the user's OK before the final render** (snapshots or a low-res draft with the cut list, the graphics-per-beat table, the music shortlist (§6) and timings). The user listens first and returns timestamped notes.
7. **Audible cue (earshot plugin, when installed):** the user may be away while things run. Play one cue when a preview is ready for their OK and one when a final render is handed over: load the `earshot` skill and take the "Base directory" it shows (not the folder named in its text), then run `python "<base>/scripts/play.py" notification </dev/null` (preview) or the same with `task-completed` (render). Keep the `</dev/null`: the script reads stdin. It follows their earshot settings, so don't pass `--test` or change its config. Skip silently if earshot is absent. Its sounds are interface signals: never put them in a video.

## 0A. Script from content: planning reels people cannot scroll past

Do this after the transcript is checked (§0 steps 1–2) and **before** any cut, graphic or music is planned. It turns a long video into a small set of scripted reels, and the script is what the user approves. Two goals, in this order: **the reel is watched to the end and rewatched** (watch-through is the main thing short-form platforms reward), and **it is passed on or followed** (shares, saves, follows are what turn views into natural growth, not paid reach). Everything below serves those two, inside the brand and truthfulness rules (§1, §11). These are craft heuristics, not platform guarantees: say so if asked, and use real analytics to correct them (step 11).

### 1. Define the job of each reel first
Write one line per reel before looking for clips: **who it is for** (a group of real people, e.g. nurses in the constituency, parents of school-age children), **what they will feel or learn**, and **what they should do next** (send it to someone, save it, follow, comment an honest answer). A reel without a named viewer and a next action is not made yet. One reel, one message (§1).

### 2. Mine the moments (scorecard, not gut feeling)
Go through the whole transcript and list every candidate passage with timecodes (a sentence to a short paragraph, 8–45 s of speech). Score each 0–3 on:
| Criterion | 3 means |
|---|---|
| **Hook strength** | opens with a surprise, a hard number, a direct claim, a question the viewer already has, or a conflict, within its first 1.5 s |
| **Stands alone** | a stranger understands it with no context from the rest of the video; no "as I said before", no unexplained names |
| **Stakes / emotion** | something real is at risk or gained for real people (money, health, time, dignity), felt not just stated |
| **Concrete proof** | a number with an official source (§1), a named place, a story with a person, a before/after |
| **Payoff** | the passage ends on a resolution, a turn, a promise or a punchline, not mid-argument |
| **Shareability** | someone would send it to a specific person ("this is about your mum", "you need to hear this") |
Keep passages scoring **≥ 12/18 with Hook ≥ 2 and Stands alone ≥ 2**. Cut the rest, even if the speaker is proud of them. Ceremonial parts, thanks, procedure and long lead-ins score low by definition. **Auto-reject a passage that is a person reading prepared text** (reports, bills, ceremonial speeches, „how it works” explanations) unless it contains a sentence that is itself a claim, an attack or a number you can lead with, and then cut only that sentence; such reels got 187–277 views and 4–7 s average watch on this page. Prefer a person speaking to the viewer, on location or at the lectern with energy, or attacking someone. Best reels on the page: a PM claim 61 s, an on-location MP asking the audience a question 29 s, an MP in the corridor to camera 27 s. List what you rejected and why in one line each, so the user can overrule you.

### 3. The stand-alone test
For each kept passage, read it cold as if it were the first thing you ever saw from this person. Three questions: *Who is talking about what? Why should I care in 3 seconds? Is there a reason to stay until the end?* If one answer is no, fix it with an on-screen context card, a re-ordered opening, or a different passage. Never fix it by changing what was said (§0 step 2).

### 4. Hook craft (the first 3 seconds decide the reel)
The hook is **three things at once in the first 1.5 s**: a line the speaker says (or a text on screen), a visual that moves, and a sound accent. They must say the same thing. No logo sting, no greeting, no "Tisztelt Ház", no throat-clearing, no fade-in from black (§4 cover rule).
Hook patterns that work, pick the one that is *true to the passage*:
- **The number**: a surprising figure said or shown first ("10-ből 7 nő nem jut el...") and then explained.
- **The claim**: the boldest honest sentence of the passage, first, then the explanation.
- **The question the viewer already has**: "Miért tart 8 hónapig egy időpont?" answered by the passage.
- **The contrast**: before/after, promise/reality, "ők mondták / mi csináltuk" (only with sources).
- **The stakes**: what the viewer loses or gains, in their words, in ≤ 7 words.
- **The open scene**: start on the result or the place, not the arrival (events, §11).
- **The pattern break**: a hard visual or sound change on the first frame (a stamp, a snap zoom) when the words alone are soft.
Rules: the on-screen hook is ≤ 7 words, Poppins 800 caps, one coloured word; it must be answerable by the reel (a hook the reel doesn't pay off is bait and burns trust); **write three hook options per reel**, each using only words actually spoken or a faithful paraphrase, then pick one and say why. Cover/frame 0 uses the same hook (§4).
**Hook gate (a reel that fails it is not built; it comes from real analytics: a reel with a small „8 ÉV UTÁN: FORDULAT” title and the news at 14 s kept 4.5% of viewers):**
1. **Stake or news in the first 3 s, full screen.** The first scene is a full-frame kinetic card, or the speaker with the hook line large and central (§4A), and it states the *what* (what changed, what is at stake, the number), not only a mood. A small title, a date counter or a vague teaser („fordulat”, „megvan a döntés”) fails.
2. **The main fact is spoken or shown by ~8 s.** If the passage says it later, re-order (open on that sentence) or put a card with the fact over the opening. The payoff keeps the *consequence and the turn*, not the fact itself. **History and background (a timeline, „8 éve…”, „2018”) never come before the news:** one clause after the fact is enough, the rest goes after the first re-hook. A verdict with no subject („NEMMEL SZAVAZTAK”: who, on what?) is not a stake either; name the subject in the same line.
3. **Cold test:** freeze the frame at 1 s and at 3 s. A stranger must be able to say what the reel is about from the picture alone, sound off. If not, redo the opening.
4. **Length:** default **20–30 s**; hard cap 45 s unless every 8 s has a re-hook (§5). Over a year of this page, every reel with retention (average watch ÷ duration) ≥ 0.55 was 19–30 s long, 45–60 s reels averaged 0.22, and anything over 90 s 0.12. A 60 s+ cut is only for an MP's own speech where the speaker is the draw. Target retention ≥ 0.35.
5. **A claim, not a label:** frame-0 text must be a claim or an attack in the speaker's words or place (the 168k reel: „PÜSPÖKÖK A KÖZÉLETI VITÁBAN / AZ EGYHÁZAT HITÉLETI KÉRDÉSEKBEN SENKI…” on screen from the first frame; the 187-view reel: „ÉVENTE JELENTÉS: MAGYARORSZÁG ÁLLAPOTA”). A topic banner („X: így működik”, „Történelmi lépés”) fails; it also fails to announce importance („Történelmi időket élünk”). Speech is already running at 0.2 s; the name insert comes later (~10 s).
6. **Captions as rhythm:** one large caption block at a time (1–4 words, one coloured), never a sentence that starts mid-clause; for a to-camera piece lead with a direct address word or the place („FIGYELEM”, „Itt állunk a Karmelita…”), see `references/performance.md` for the three best reels frame by frame.
7. **Best visual first:** the strongest graphic of the reel (the one that acts out the idea, §4A) goes in the first 3–8 s, never at the end; if the beat sheet has a key graphic after 15 s, move it up.
Write the gate result (1 s frame, 3 s frame, time of the main fact) in the script before building.

### 5. Beat sheet: retention is designed, not hoped for
Every reel gets a beat sheet with a time for each beat. Default budgets:
| Reel length | Hook | Setup | Escalation | Payoff | Beats |
|---|---|---|---|---|---|
| 15–20 s | 0–2 s | 2–6 s | 6–14 s | 14–18 s | 4–5 |
| 30–45 s | 0–3 s | 3–10 s | 10–32 s (2–3 turns) | last 6–8 s | 6–9 |
| 45–60 s | 0–3 s | 3–12 s | 12–45 s (3–4 turns) | last 8–10 s | 9–12 |
Per beat write: source timecode, the line (verbatim), the visual (§4A), the sound (§6), and **the reason to keep watching** (what question is open, what is about to be revealed).
Mechanics to build in:
- **Open a loop in the first 5 s and close it only in the payoff.** The hook promises, the setup deepens it ("and it gets worse / and here is the surprising part"), the payoff delivers. Give the main fact by ~8 s (hook gate, §4) and hold back the consequence, the turn and the payoff for the last third.
- **A re-hook every 5–8 s**: a new fact, a turn ("de..."), a number landing, a visual change, a sound hit. Mark each on the beat sheet. If a stretch of 8 s has none, cut it or add one.
- **Cut for pace**: remove pauses, fillers, repeated points and the sentence that restates the previous one (§1 filler rule). Target a spoken pace of about 3 words per second after cuts; if the speaker is slow, tighten the gaps to ~0.15 s, don't speed the audio.
- **Pattern interrupts** (picture or sound changes) at the re-hooks, from the §4A vocabulary: punch-in, kinetic card, number counter, drawn chart, wipe, SFX hit. Alternate framing 100%/~112% on jump cuts.
- **Place the payoff late and land the ending hard.** The last words are the strongest line of the reel, then straight into the outro wipe (§5). No wind-down, no "thank you", no summary after the payoff.
- **Per §11, end on the positive goal**, never on the problem: the payoff of a problem reel is the turn toward what we do or what the people will get.
- **Loop-friendly ending:** where the last line can echo the first (a callback to the hook word or number) do it, so a replay feels seamless; the outro stays as is.

### 6. Collage rules (when no single passage is enough)
Use a collage only when the story needs two or more passages (a claim here, its proof there). Rules: order the pieces by the story, not by the source timeline; each piece is a complete thought (never cut mid-sentence); the **seam is designed**: a card, a wipe or a punch-in plus a sound, and the next piece starts on a new idea; never join pieces so that the speaker seems to say something new (§0 step 2, §1); mark in the script that pieces were reordered; keep the same camera/crop logic (§5 fixed framing); a collage is still one message.

### 7. One source, several reels: make a portfolio, not clones
From one long video plan **3–6 reels with different jobs**, not the same point six times: a number/fact reel, an emotion/story reel, a local-impact reel, a "what we will do" reel, one bold-claim reel. Each one uses a different hook pattern and a different main visual device so the feed does not look repetitive. State which reel is the **lead** (best for a cold audience) and post order. If two reels cover the same passage, merge them. Where a topic has depth, mark reels as a series (same graphic look, "1/3" style cue only when the user wants it) so a viewer of one is pulled to the next.

### 8. Growth levers (pick one per reel and design for it)
- **Send-to-someone**: useful or personal ("ezt küldd el annak, aki...").
- **Save**: a clear fact, checklist or deadline people will want later; make the one number or rule big and readable for 2 s.
- **Identity / pride**: "this is about us / our town / our profession", with the local angle (§11) in the first 5 s.
- **Follow**: the reel makes a promise that continues ("a következő részben...") only when a next part really exists.
- **Comment**: end the post copy with one honest, specific question the viewers can answer from their own life, never "comment YES if you agree" or any engagement bait (§9).
Never trade truth for reach: no outrage built on unsourced claims, no cropped quote that changes meaning, no manufactured controversy. Natural growth is trust: a viewer who finds the reel accurate once follows, and one who is misled once does not return.

### 9. Truthfulness and brand check on the script
Before sign-off every quoted line and number in the script is checked against the transcript and a source (§1); opponents' names and claims are sourced; no real poster or campaign material; no invented quote in a hook, card or caption (§0 step 2). If the best hook needs a number you cannot source, use the next hook option.

### 10. The script document and sign-off
Write one file per reel, `<job>/work/scripts/N_topic.md`, and show the user a summary table first. Required fields:
- **Viewer and next action** (step 1); **growth lever** (step 8); **lead / series position** (step 7).
- **Hook options (3)** with the pick and the reason; **one-sentence story**; **ending line**.
- **Beat sheet** (step 5): time, source timecode, verbatim line, visual, sound, reason to keep watching; re-hooks marked; collage seams marked.
- **Scorecard** of the moment(s) and anything rejected.
- **Truthfulness table:** each line/number → transcript time → official source or "a felszólalásban idézett adat".
- **Music brief** (§6) and **post copy draft** (§9).
The user approves or edits the script (a changed hook or reordered beat is a new version). Only then do §0 step 5 (graphics-per-beat table, taken from the beat sheet), the cut and the build start.

### 11. Close the loop with real numbers
After posting, ask the user for each reel's analytics (typically available in Meta Business Suite / YouTube Studio): **3-second hold rate** (how many stay past the hook), **average watch time and % watched**, **completion rate**, **replays**, **shares, saves, follows from the reel**, and the top drop-off second if shown. Append them to `<job>/learnings.md` with the reel's hook pattern, length, growth lever and music, and a one-line reading ("hook lost 60% in 2 s: the number came too late"). Before the next batch, read that file and change the plan accordingly: a weak 3-second hold means rework the hook, a drop at a certain beat means cut or re-hook there, many shares but low completion means the idea is good and the pacing is slow. Never claim a reel will perform; state what you changed and why. **Calibrate against `references/performance.md`** (real numbers from the Facebook page: the recent baseline is ~1.1k views per reel, not the spring hits; ~50% hook rate; the hits had 54–66% hook; the export has no 3-second column, so compute retention = average watched seconds ÷ duration). Judge a new reel against the Oct–Dec baseline. Read the numbers in Meta Business Suite > Insights > Content (columns: views, viewers, interactions, comments, shares, saves, follows, average play time, 3-second views); hook rate = 3-second views ÷ views. Add each new batch to that file. **Post text and title:** write them like a person talking (a claim, a feeling, a first-person line: „Ezek miatt vagyunk mérgesek”, „Szilveszterkor is rendelek!”), never like a press release („Nyolc év után lezárulhat…”). For a plain news item without strong footage, offer a photo card with a sharp line as the cheaper alternative to a reel; photo posts averaged several times a reel's views on this page. **Cadence: at most two reels a day**, spaced out; on this page days with 1–2 reels had a median of 4.3–5.3k views, days with 3+ only 1.3–1.6k (year data, `references/performance.md`). If a batch has more reels, hold the weaker ones for another day, and publish a photo card or a text post between them. Weekend and evening slots looked stronger; test one before relying on it. **End on a question to the audience** when the topic allows („Szerinted mi legyen…? Írd meg a kommentek között!”): such reels had about six times the comments.

## 1. Editorial rules

- **Cut ceremonial openers** ("Tisztelt Ház!", "Tisztelt Elnök Asszony!"). The parliament setting comes across through the footage and the name insert.
- **Open on the strongest sentence.** If the punchline comes later, open with it (whole sentence, or the strongest clause of it), then play the full passage. Only reorder whole sentences; never change what a sentence means.
- **End where the user says the thought ends** — on the last word of the closing sentence, then straight into the outro transition. Don't pad with "just in case" footage. When the user pastes a passage to include ("ez a teljes bekezdés legyen benne"), include all of it, word for word as spoken.
- **Never clip a word.** This is the correction the team makes most often. Whisper's word timings are not cut points: a word often sounds on after its whisper end, and a quiet spot just before a final consonant looks like silence. Do not pick cut points by hand, from whisper times or by the quietest moment near them, and do not write a job-specific cut script. `build.py` finds each end with `scripts/edges.py`, which transcribes trial cuts to see where the last word is heard whole and where the next begins; run it in a Python that has faster-whisper with large-v3, the one that made the transcript. Before every preview run `python edges.py --check` in `<job>/work/` (add `--write` to apply) and show its report: no edge may say `CUTS THE WORD NOW` or `INCLUDES NEXT WORD`; if it warns that faster-whisper is not installed, stop and fix that first; listen to every `tight` or `UNVERIFIED` one, or end the segment on a sentence followed by a pause.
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
| Name insert | left, x≈36, y≈1626–1830 | name + title, §4 |

- **Logo:** placed over the video *as is* — no white plate, no backing (team decision). Hide it while a full-screen graphic is up (it disappears on navy), show it again when the speaker is back. Not shown over the outro (the outro has its own).
- **Name insert (team decision): the TISZA name insert as in the team's reference video (Csőszi Attila).** Use `assets/lower-third/insert-template.html` (`build.py` does this by default; do not draw another insert). A white rounded box with the name in bold brand blue `#253BA3` ALL-CAPS, and under it a blue gradient band (dark navy `#1E2447` on the left to light blue `#66ACC8` on the right) with the title in white ALL-CAPS, two lines when long. It builds from a small white square that grows into the box while the band opens from its dark end; name and title rise into place; on exit they drop and the band and box retract left and collapse downward. Left-aligned at x≈36, y≈1626 (the lower left, below the captions); widths follow the text. Only for the MP whose speech or video it is (name and title from the job); never label other people. Default 4.7 s on screen minimum (about 1.7 s in, hold, 1.35 s out); `insert_len` in the job spec sets it, 6 s is comfortable. Timing and shapes were measured from the reference every 0.1 s: change them only by comparing frames with the reference, and snapshot the hold and the exit before showing it. Show it **once, early** (after the hook, ~3–9 s). **No name insert at the end** (team decision). The older Lower-third NEW motion files remain in `assets/lower-third/source/` for history only. Font: Poppins stands in for the reference's heavy geometric sans.
- **Panels:** navy, radius ~28, one message each, readable on a phone in 3 seconds. Enter with a short ease-out (0.3–0.45 s), leave faster.
- **Cover / frame 0** (it is the thumbnail): the speaker is on screen with the hook text **above their head**, between the UI zone and the top of the head (y≈200–330, clear of the logo), Poppins 800 caps, max ~7 words, one coloured word. Readable on the first frame, never a fade from black.
- **The hook must hit hard, visually and in sound:** the hook line big and central (it may be larger than the cover band), animated in and out with energy, with a sound effect on its entrance or exit. A small static title is not a hook. Changing the cover must not shift the cut: picture and sound stay frame-locked to the source.
- **Full-screen cards** (key quote, key number): navy background, big Poppins 800, one coloured word. Hide the logo while they show.
- Recurring motifs that worked: a stamped word struck through in red ("JELSZÓ"); icon cards struck through with one red line ("hol született / mennyit keres / hol él" — conditions that shouldn't matter); a chain of linked pills turning cyan; a poster tearing away to reveal results; a counter-animated data card with its source; a building whose windows light cyan, then turn red on the negative word.
- **Footage:** keep the parliament feed as it is, wide chamber shots included; don't punch into them.
- **B-roll / stock:** allowed when needed, but **ask the user first**. Sources: Pexels or Pixabay video (free licence), or footage public institutions publish for reuse (parliament, ministries, hospitals). AI-generated images or B-roll only with the user's OK for each use. Otherwise use a drawn brand illustration. Health topics stay calm, never graphic.

## 4A. Motion graphics craft (read before building any graphic)

The brand rules above say where graphics may sit and what colours they use; this section says what makes them good. A graphic that only fades in as a flat card is a failure, even if it is on brand.

**Every graphic has three phases:** an entrance with energy, a hold with *continuous* motion (slow drift or scale, a pulse, a counter ticking, a line drawing, a glow breathing), and a fast exit. No still holds longer than 0.8 s.

**Entrances, pick one per graphic and vary them within a reel:** words rising out of masks (staggered 40–80 ms, on the beat the word is spoken); a clip-path wipe or circle reveal; a shape drawing itself (SVG stroke-dashoffset, `getTotalLength`); a bar or line growing from its origin; scale-up with overshoot (`back.out(1.7–3)` or `elastic.out(1,0.5)`); a number counting up to its value. **Exits** are a wipe, a drop or a slide, shorter than the entrance. A plain opacity fade is only the *last* ingredient, never the whole animation.

**Easing vocabulary:** `expo.out` for arrivals, `power4.inOut` / `power3.inOut` for travel, `back.out` for pops, `elastic.out` for punches on the key word, `sine.inOut` for ambient loops. Don't use `power2.*` or `linear` as the main ease of a hero element.

**Layout and depth:** big type (hero line 100–140 px, hero number 300–460 px), one hero element per graphic, supporting text ≤ 40% of its size. Add depth with a soft glow or gradient behind it, a drop shadow on panels, a parallax drift between layers. Full-frame takeovers are welcome for the hook and for the one key number (navy `#0E163D` background, logo hidden); small panels are for supporting facts. Colour still follows meaning (§2).

**Sync:** graphic beats are placed from the transcript's word times (`{{t:SRC}}`), not by eye. The key word lands with the visual accent *and* the sound (§6). A graphic that appears after its sentence has ended is late.

**Draw real shapes, not stock boxes:** draw the thing the speaker talks about (a route, a timeline, a bar pair, a map pin, a window, a letter) in SVG with brand colours, instead of a rounded rectangle with a caption.

**Don'ts:** no card that just fades in; no more than two different easings fighting in one graphic; no text under 28 px on a panel; nothing on the face (§4); no invented numbers; at most one new graphic per ~2 s.

**Reference implementations** (copy the technique, change the content): `references/example-gfx/g1-kinetic-hook.html` (full-frame hook with counter and masked words), `g2-drawn-chart.html` (two bars with value tickers, tension build, pulsing harm bar), `g3-word-emphasis.html` (word-synced card with highlighter sweep and punch), `g4-route-timeline.html` (self-drawing route with a travelling dot and popping stops). `r1`–`r6` show the older, calmer motifs and are the *minimum*, not the target.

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
- **Music mix:** a bed that runs **the whole video**, quiet in the background (≈ −30 LUFS, roughly 16 LU under the speech; if in doubt, quieter — "the music is loud" is a common note), **3 s fade in, 3.5 s fade out** ending with the outro. Instrumental only (a vocal under speech competes with it and is a common reason a track feels "weird"). It must be **modern, with tempo and a clear pulse**, in the style of popular short-form content: not sleepy library music, not experimental or ambient noise, not triumphant when the topic is a problem.
- **Music selection is a procedure, not a guess.** Relevance is the most common complaint, so never pick the first hit:
  1. **Write the music brief first**, from the reel's topic and arc: one emotion word, a genre, a tempo range and 3–5 search keywords that describe *sound only* (never a person, party or topic from the job). Mood map: scandal/anger → dark, tense, driving, 100–120 BPM, minimal bass and drums; harm/loss → sad, foreboding, slow pad with a soft pulse, 70–90 BPM; data/critique → driving electronic pulse, 105–125 BPM; family/hope → warm, uplifting acoustic-electronic, 90–110 BPM; birth/health → tender, soft piano or strings, 60–80 BPM; constituency visit/positive result → bright, upbeat pop-electronic, 110–128 BPM; meme/trend → whatever the trend uses (§11).
  2. **Search the team playlists only** (see Sources): list the tracks of the right playlist, match them against the brief by title, length and a short listen, and keep a shortlist of **3 candidates** per reel. Serious reels never use the unserious playlist.
  3. **Audition before choosing:** download each candidate's audio into `<job>/work/music/` and check it: duration ≥ the reel, instrumental (the unserious playlist may have vocals: keep them out of the way of the speech), tempo and mood match the brief, no abrupt drops or silences, audible pulse in the first 5 s. Use the `audio-listening` skill when available (`describe_audio.py` for a written description, `look_at_audio.py` for loudness and structure). Reject on any miss and say why. If you cannot listen, say so and mark the pick as unlistened.
  4. **Show the shortlist in the preview:** for each reel the chosen track and two alternates with title, artist, source link, licence, BPM/mood and the one-line reason it fits. The user decides; a "this music doesn't fit" note swaps in an alternate, not a new random search.
- **Sources: the team's three YouTube playlists, nothing else.** The team chose them; do not search other catalogs unless no playlist track fits, and then ask the user first.
  1. **Epic Music (No Copyright)**: https://youtube.com/playlist?list=PLfP6i5T0-DkIoOYMkO3N5eTKngUvhV56p . Big, cinematic, driving: strong for hooks, results, tension.
  2. **Political No Copyright Music**: https://youtube.com/playlist?list=PL7pkSK1xbGD7Orsg07SVSVeXYDP6PgN4n . The default for serious political and parliament reels.
  3. **TikTok Songs 2026, the unserious folder**: https://youtube.com/playlist?list=PLTo6svdhIL1cxS4ffGueFpVCF756ip-ab . **Only** for funny videos, montages and very topical, trend-led videos (§11). **Always ask the user first and say clearly, in bold, that this is the unserious folder and why this video qualifies; use it only after they say yes.** Never for health, loss, harm or any grave topic. These are popular commercial songs: Facebook or Instagram may mute or remove the video, so tell the user that in the same question.
  - **How:** with yt-dlp (`setup.ps1` installs it). List a playlist: `yt-dlp --flat-playlist --print "%(id)s | %(title)s | %(duration_string)s | %(uploader)s" <playlist url>`. Download one approved or shortlisted track: `yt-dlp -x --audio-format mp3 -o "<job>/work/music/%(title)s.%(ext)s" <video url>`; build.py takes it from `work/` by file name.
  - "No Copyright" in a title is the uploader's claim, not a licence. For every pick, read the video description with `yt-dlp --print description <video url>` and report the uploader's stated terms and any required credit; if there are none or they are unclear, say so next to the pick and put the credit line in §9 form. Never invent a licence.
  - Avoid NC licences and BBC Sound Effects. Hungary and the EU have no US-style fair use, so when a track relies on fair use, tell the user Facebook may mute or remove the video.
  - Sound effects are separate: see below.
- **Say which track, from where, under which licence, why it fits, and whether you listened to it.**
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
- **Always strip encoder signatures from every delivered video** (user's rule): no `Lavf` / `Lavc` tags, no x264 string inside the video stream, no inherited metadata. `finalize.py` does it; for a file made any other way, run this as the **last** step (no re-encode), then check that no `x264 - core`, `Lavf` or `Lavc` bytes remain: `ffmpeg -i in.mp4 -map 0 -c copy -map_metadata -1 -map_metadata:s -1 -map_chapters -1 -fflags +bitexact -bsf:v filter_units=remove_types=6 -movflags +faststart out.mp4`. The AAC encoder writes its own `Lavc` string into the audio, so encode audio with `-flags:a +bitexact`; in an already encoded file a stream copy keeps it, so overwrite the `Lavc…` bytes with the same number of zero bytes and check that the decoded audio MD5 is unchanged. An artist or title the user asks for is added with `-metadata` in the same command; never invent camera or software tags.
- Before saying it's done: `hyperframes check` with no errors; snapshots of every graphic moment, the logo hide/show, the name insert, and the end transition; scan the final file for frozen/repeated frames, single-frame jumps (stutter, blue flashes) and silent gaps; check audio–video sync at the start, middle and end against the source; listen to the last 0.5 s of every clip (no clipped word); measure loudness and true peak; report the numbers.
- Review a seam you changed frame by frame (just before / just after), not only at round timestamps.
- **Motion review gate (graphics):** for every graphic take snapshots at five moments *inside* the animation (start of entrance, mid-entrance, entrance done, mid-hold, start of exit), not just the end state, and score each graphic against §4A: entrance has energy, hold has continuous motion, exit is faster than the entrance, hero element is big, colour follows meaning, text ≥ 28 px, nothing on the face, graphic lands on its word. Fix and re-snapshot anything that fails, at most 2 rounds; then list what is still weak next to the render. Also confirm the graphics-per-beat table (§0) is met: a visual change at least every 3 s.

## 11. Creative videos

Talking to camera, constituency events and visits, explainers, street interviews, trend and meme formats, and any video that comes with a full script and editorial guide.

**What stays the same:** the brand system (§2), captions (§3), logo and name insert (§4), the outro and its wipe (§5), sound quality and licensing (§6), typography (§7), AI rules (§8), post copy (§9) and delivery (§10). Truthfulness stays too: no invented quotes or numbers, sources on screen, opponents named correctly.

**What is freer, and expected to be bolder:** creative videos should look like current top short-form content: full-frame kinetic type, big numbers, drawn charts and routes (§4A), a faster rhythm, hard hooks. Keep the brand colours and typeface; do not keep the calm look of the parliament reels. Pacing, layout, graphics, music energy and the number of sound effects are all free. Graphics may sit anywhere outside the face and the platform UI zones; cuts every 1–3 s are fine; music may be upbeat or trending; effects may follow every visible action, still gentler on health and social topics.

**A script or editorial guide is the brief.** Follow it shot by shot. When there is none, write one from the footage or topic per §0A and get it approved first. Where it conflicts with these rules (brand colours, unsourced numbers, an unlicensed track), say so and propose the closest compliant version instead of silently changing it.

**Story (brandbook „szendvicskommunikáció”):** problem or legacy → what we do → the positive goal people will feel, and always what it means locally (the town, the constituency, the people there). Hook in the first 1–2 seconds; end on the positive goal, never on the problem.

**Trends and memes:** welcome, and the more topical the better: trending formats, meme structures, trending sounds, a light or humorous tone. Keep it truthful and on brand: no fabricated quotes, no edited or AI-generated faces or voices of real people (§8), and any claim about an opponent sourced. Music comes only from the team playlists (§6): the TikTok playlist is the unserious one, so ask first and highlight it before using it for a funny or topical video.

**People on camera:** filming residents needs their agreement; show their names only if they agreed. Children only with a parent's consent; ask the user if unsure.

**By type:**

- **Talking to camera:** the first sentence is the hook. Cut out pauses, false starts and filler words with jump cuts, and hide them by alternating framing (100% / ~112% punch-in on emphasis). Captions on every word. Name insert once, early.
- **Local event or visit:** open on the result or the place, not on arrivals. A location card (place, date in Hungarian format) early on. B-roll cut on the sentence; the MP's voice or a short to-camera line carries the story.
- **Explainer:** one idea per card, one number per card with its source. Voiceover only in the MP's real voice (never AI). Results may close on the brand line „Vállaltuk. Teljesítjük.” when it fits.
- **Street or interview:** the MP's question can appear as a short text card; residents' answers are captioned like speech, with a dash (–) marking a change of speaker. Keep the residents' words as said.

Length: as short as the message allows, at most 90 seconds (brandbook).

## Recommended plugins (recommend installing; use them once installed)

**Recommend, once per session at the first job, every plugin below that is not installed** (earshot, sfxwright, Motion Reel, Remotion, AI Producer by OpusClip; judge by whether its skill is in your skill list). Name each missing one with its one-line benefit from below, and offer the install: in the Claude desktop app, search the plugin catalog (`SearchPlugins`) and show the install card (`SuggestPluginInstall`); elsewhere give the plugin's name to add from the plugin list (sfxwright: see README). Never install anything yourself, never block the job on it, and don't repeat the offer if the user ignored it.

HyperFrames builds and renders every video. These plugins may feed it, never replace it, and none of them changes §1–§10: brand colours, logo, captions, name insert, outro, loudness and the user's approval before the final render stay as written.
- **Motion Reel**: for a creative video (§11) that needs a showreel-style motion piece, 3-D or a beat-grid-timed sequence. Render its piece as a clip (1080×1920, source frame rate), name the clip in `reels.json`, and let `build.py` cut it in like footage. Do not use its music: music comes from the team playlists (§6).
- **Remotion** (its skills): reference only, for animation, caption and chart ideas. Do not render with Remotion. To reuse existing Remotion code, use the `remotion-to-hyperframes` skill.
- **AI Producer by OpusClip**: a cloud editor, so it uploads the footage to a third party. **Ask the user before any upload, name what is uploaded, and never upload without a clear yes.** Use it for ideas on cuts or reframing at most; its output is not a TISZA deliverable.
- **earshot**: audible cue when a preview or render is ready (§0 step 7), so the user can step away during renders.
- **sfxwright**: sound effects (§6): checks and licence-tracks effects, and synthesises clicks, whooshes and impacts with no download.

## Bundled files

Pipeline: copy `scripts/*.py` into `<job>/work/`, write this skill's base directory into `<job>/work/skill_dir.txt`, then `make_vertical.py` → `build.py <id>` → `hyperframes check` + snapshots → preview to the user → `hyperframes render --quality delivery -o renders/delivery.mp4` → `finalize.py`, one reel at a time.

- `scripts/make_vertical.py` — 16:9 feed → 1080×1920 with one fixed crop per camera shot, source frame rate kept; `--detect` lists camera cuts to start `shots.json` from.
- `scripts/build.py` — the reel generator: `job.json` (name, title, logo variant, whisper fixes) + transcript + `reels.json` (segments, highlights, sfx, music, logo-off windows, zoom, `tail_src`) → one HyperFrames project per reel (captions without widows, insert, one logo variant, gapless frame-aligned cuts snapped to silence, normal-speed tail under the wipe, outro, music bed, `data-fps` = source fps) plus `captions.srt` and `timing.json` with the final cuts. Read its docstring.
- `scripts/edges.py` — finds and verifies end cuts (§1 "Never clip a word"); `build.py` uses it, and `--check [--write]` audits the edges in `reels.json`.
- `scripts/finalize.py` — two-pass −14 LUFS / −1 dBTP normalisation into `kesz/`, with a limiter that lowers its ceiling until the AAC file measures ≤ −1 dBTP.
- `references/performance.md` — real analytics from the page (hook rate, average play, titles of the hits and the misses); read it before planning a batch and update it after each one.
- `references/example-reels.json` and `references/example-gfx/` — the six reels' specs and graphics layers as worked examples (stamp + red strike, struck-out icon cards, chain, poster tear + data cards, hospital windows, price tag on a panel; `r1`–`r6`, the older, calmer baseline) and `g1`–`g4`, the motion-graphics targets of §4A (kinetic hook with counter, drawn chart, word-synced emphasis card, route/timeline).
- `assets/lower-third/` — the name insert (§4): `insert-template.html` (HyperFrames composition with `__NAME__`, `__TITLE__`, `__DUR__`) and `source/` with the team's original Motion files (`.moti`, preview `.mov`, PNGs; vertical and horizontal, NEW and older versions).
- `scripts/sound_search.py` — Openverse search and download with the licence recorded beside the file (§6). Read its docstring.
- `assets/tisza-frakcio-logo-vertical-blue.png`, `assets/tisza-frakcio-logo-vertical-grey.png` — the logo for light / dark footage.
- `assets/outro-25fps.mp4`, `assets/outro-30fps.mp4` — the official outro, H.264 1080×1920.
- `assets/sfx/` — the team's recurring effects: `whoosh.mp3` (transition into the outro), `click-soft.mp3`, `pop.mp3`, `stamp.mp3`, `riser.mp3`, `bassdrop.mp3`, `whimpact.mp3`, `sfx_002/005/006/009/010.mp3`. Refer to them by file name in `reels.json`; `build.py` takes any file it doesn't find in `<job>/work/` from the skill's `assets/` (logo, outro, sfx, music), so don't copy them into each job. A file of the same name in `<job>/work/` overrides the bundled one.
