# Ruchi Music 🎧

A Telegram group voice-chat music bot starter built with Pyrogram, PyTgCalls, yt-dlp and FFmpeg.

## Features
- Search and play audio with `/play`
- Separate queue for each group
- Pause, resume, skip and stop controls
- Multiple assistant user sessions (up to four configured)
- Group-admin and sudo access checks
- Optional sudo broadcast command

## Important
A Telegram bot account cannot itself stream audio into a group voice chat. At least one assistant **user account** session is required. Add that assistant to the group and grant it permission to manage video chats. The bot should be added so it can send command replies. **Start a group voice chat before using `/play`**; this starter does not create or schedule the voice chat automatically.

Use a Linux VPS/server for persistent playback. The code is pinned to the PyTgCalls 2.2.x API family (2.2.11). Newer stable PyTgCalls 3.x releases exist, but this starter has not been migrated or tested against their API; do not upgrade the dependency without updating and testing the player implementation. Termux on Android may encounter native-library compatibility issues and Android background-process restrictions. This repository has not been tested on your specific host yet.

## Install on Ubuntu/Debian

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip ffmpeg git
git clone https://github.com/Dk-Hunterx/Ruchi_music.git
cd Ruchi_music
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
nano .env
python bot.py
```

## Configuration

Fill in `.env` with your own values:

- `API_ID`, `API_HASH`: from https://my.telegram.org
- `BOT_TOKEN`: from @BotFather
- `OWNER_ID`: your numeric Telegram user ID
- `STRING_SESSION`: first assistant user session string
- `STRING_SESSION2` to `STRING_SESSION4`: optional extra assistant sessions
- `SUDO_USERS`: optional comma-separated numeric Telegram user IDs
- `LOG_GROUP_ID`: optional destination for /broadcast
- `DOWNLOAD_DIR`: optional audio folder

Never commit `.env`, Telegram session files, cookies, or credentials. The repository includes `.gitignore` rules for these sensitive files. If a session string is exposed, revoke that Telegram session immediately.

## Commands

- `/play <song name or URL>` — prepare and play audio
- `/pause` — pause playback
- `/resume` — resume playback
- `/skip` — skip the current track
- `/stop` — stop and clear the group queue
- `/queue` — show queued tracks
- `/ping` — check bot response
- `/help` — show commands
- `/stats` — sudo-only runtime summary
- `/broadcast <text>` — sudo-only send to LOG_GROUP_ID

Playback commands require the sender to be a group administrator or configured sudo user.

## YouTube cookies
yt-dlp can often access public media without cookies. Some videos may require authentication or additional verification. Cookies are not required by default; if used, keep the cookie file private and out of Git.

## Notes
- Install and test FFmpeg on the host (`ffmpeg -version`). yt-dlp uses FFmpeg for MP3 post-processing.
- The current queue is in memory only; pending tracks are lost if the process restarts.
- Assistant sessions are assigned to chats in rotation. They are not a high-availability failover system.
- Pyrogram 2.0.106 is archived upstream; consider a planned migration to a maintained MTProto client after validating compatibility with the chosen PyTgCalls version.
- Respect copyright and the terms of the media services you use.
- This is a starter implementation, not a guarantee of production readiness. Validate dependency compatibility and voice-chat playback on your deployment server before running it continuously.
