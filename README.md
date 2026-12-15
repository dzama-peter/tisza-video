# tisza-video

Claude Code skill: TISZA-frakció video editing house rules.

## Install on a new computer

As a Claude Code plugin (for people who only use the skill):

```
/plugin marketplace add dzama-peter/tisza-video
/plugin install tisza-video@tisza-video
```

Then ask Claude to "set up the tisza-video skill": it runs `setup.ps1` (Windows), which installs FFmpeg, Node.js,
Python, faster-whisper with the large-v3 model (about 3 GB), yt-dlp (music from the team's YouTube playlists) and the HyperFrames skills.

As a git clone (for people who change the skill):

```powershell
git clone https://github.com/dzama-peter/tisza-video "$HOME\.claude\skills\tisza-video"
git -C "$HOME\.claude\skills\tisza-video" config core.hooksPath .githooks
```

The second line turns on the push hook (once per computer).

## Recommended plugins

The skill works without them, recommends installing each missing one at the first job, and uses them once installed:

- **sfxwright** (make, check and licence-track sound effects): in Claude Code, `/plugin marketplace add https://github.com/m4bwav/sfxwright.git`, then `/plugin install sfxwright@sfxwright`.
- **earshot** (audible cue when a preview or render is ready), **Motion Reel**, **Remotion** and **AI Producer by OpusClip** (see "Optional plugins" in `SKILL.md` for what each is allowed to do): add them from the Claude app's plugin list.

`scripts/sound_search.py` searches [Openverse](https://openverse.org) for CC0 / CC BY sounds; it needs no key.

## Update

```powershell
git -C "$HOME\.claude\skills\tisza-video" pull
```

## Push changes

```powershell
git -C "$HOME\.claude\skills\tisza-video" add -A; git -C "$HOME\.claude\skills\tisza-video" commit -m "update"; git -C "$HOME\.claude\skills\tisza-video" push
```

Every push rebuilds `tisza-video.zip` on the Desktop and opens claude.ai's Skills settings: upload the zip there
(replacing the old one) so the skill in claude.ai chats matches GitHub.
