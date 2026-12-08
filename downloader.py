import asyncio
import glob
import os
import uuid
from dataclasses import dataclass
from pathlib import Path

import yt_dlp

from config import DOWNLOAD_DIR


@dataclass
class Track:
    title: str
    webpage_url: str
    file_path: str
    requested_by: str


def _download_sync(query: str, requested_by: str) -> Track:
    Path(DOWNLOAD_DIR).mkdir(parents=True, exist_ok=True)
    job_id = uuid.uuid4().hex
    search = query if query.startswith(("http://", "https://")) else f"ytsearch1:{query}"

    options = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(DOWNLOAD_DIR, f"{job_id}.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }

    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(search, download=True)
            if "entries" in info:
                info = next((entry for entry in info["entries"] if entry), None)
            if not info:
                raise RuntimeError("No playable result was found.")

            matches = glob.glob(os.path.join(DOWNLOAD_DIR, f"{job_id}*.mp3"))
            if not matches:
                # Some extractors retain the original extension if FFmpeg is unavailable.
                matches = [
                    path for path in glob.glob(os.path.join(DOWNLOAD_DIR, f"{job_id}.*"))
                    if not path.endswith((".part", ".ytdl"))
                ]
            if not matches:
                raise RuntimeError("Audio download finished but no audio file was created.")

            return Track(
                title=info.get("title") or "Unknown title",
                webpage_url=info.get("webpage_url") or query,
                file_path=matches[0],
                requested_by=requested_by,
            )
    except Exception:
        # Remove incomplete downloads after extractor or post-processing errors.
        for path in glob.glob(os.path.join(DOWNLOAD_DIR, f"{job_id}.*")):
            try:
                os.remove(path)
            except OSError:
                pass
        raise


async def download_track(query: str, requested_by: str) -> Track:
    return await asyncio.to_thread(_download_sync, query, requested_by)
