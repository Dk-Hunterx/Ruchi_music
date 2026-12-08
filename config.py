import os
from dotenv import load_dotenv

load_dotenv()


def _int_env(name: str, default: int = 0) -> int:
    value = os.getenv(name, "").strip()
    return int(value) if value else default


API_ID = _int_env("API_ID")
API_HASH = os.getenv("API_HASH", "").strip()
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
OWNER_ID = _int_env("OWNER_ID")

SUDO_USERS = {
    int(item.strip())
    for item in os.getenv("SUDO_USERS", "").split(",")
    if item.strip().isdigit()
}
if OWNER_ID:
    SUDO_USERS.add(OWNER_ID)

ASSISTANT_SESSIONS = [
    os.getenv(key, "").strip()
    for key in ("STRING_SESSION", "STRING_SESSION2", "STRING_SESSION3", "STRING_SESSION4")
    if os.getenv(key, "").strip()
]

LOG_GROUP_ID = _int_env("LOG_GROUP_ID")
DOWNLOAD_DIR = os.getenv("DOWNLOAD_DIR", "downloads")

if not API_ID or not API_HASH:
    raise RuntimeError("API_ID and API_HASH are required. Check your .env file.")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is required. Check your .env file.")
if not OWNER_ID:
    raise RuntimeError("OWNER_ID is required. Check your .env file.")
if not ASSISTANT_SESSIONS:
    raise RuntimeError("Add at least one STRING_SESSION to your .env file.")
