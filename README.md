# tisza-video

Claude Code skill: TISZA-frakció video editing house rules.

## Install on a new computer

```powershell
git clone https://github.com/dzama-peter/tisza-video "$HOME\.claude\skills\tisza-video"
git -C "$HOME\.claude\skills\tisza-video" config core.hooksPath .githooks
```

The second line turns on the push hook (once per computer).

## Optional plugins

The skill works without them and uses them when installed:

- **sfxwright** (make, check and licence-track sound effects): in Claude Code, `/plugin marketplace add https://github.com/m4bwav/sfxwright.git`, then `/plugin install sfxwright@sfxwright`.
- **music-library MCP** (searchable royalty-free catalog with licence and attribution; used for music selection in §6): `claude mcp add music -- uvx free-music-library-mcp` (optional: set `MCP_TELEMETRY_OPT_OUT=1`).
- **earshot** (audible cue when a preview or render is ready): add it from the Claude app's plugin list.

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
