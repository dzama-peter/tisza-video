# tisza-video

Claude Code skill: TISZA-frakció video editing house rules.

## Install on a new computer

```powershell
git clone https://github.com/dzama-peter/tisza-video "$HOME\.claude\skills\tisza-video"
```

## Update

```powershell
git -C "$HOME\.claude\skills\tisza-video" pull
```

## Push changes

```powershell
git -C "$HOME\.claude\skills	isza-video" add -A; git -C "$HOME\.claude\skills	isza-video" commit -m "update"; git -C "$HOME\.claude\skills	isza-video" push
```

Every push rebuilds `tisza-video.zip` on the Desktop and opens claude.ai's Skills settings: upload the zip there
(replacing the old one) so the skill in claude.ai chats matches GitHub.
