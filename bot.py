import asyncio
import logging

from pyrogram import Client
from pytgcalls import PyTgCalls

from config import API_ID, API_HASH, BOT_TOKEN, ASSISTANT_SESSIONS
from handlers import register_handlers
from player import MusicPlayer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("ruchi")


async def main():
    bot = Client("ruchi_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
    assistants = []
    try:
        await bot.start()
        for index, session in enumerate(ASSISTANT_SESSIONS, 1):
            assistant = Client(
                f"ruchi_assistant_{index}",
                api_id=API_ID,
                api_hash=API_HASH,
                session_string=session,
            )
            await assistant.start()
            calls = PyTgCalls(assistant)
            await calls.start()
            assistants.append((assistant, calls))
            log.info("Assistant %s started", index)

        player = MusicPlayer(assistants)
        register_handlers(bot, player)
        me = await bot.get_me()
        log.info("Started as @%s", me.username)
        await asyncio.Event().wait()
    finally:
        for assistant, calls in assistants:
            try:
                await calls.stop()
            except Exception:
                log.exception("Could not stop voice client")
            try:
                await assistant.stop()
            except Exception:
                log.exception("Could not stop assistant")
        try:
            await bot.stop()
        except Exception:
            pass


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Stopped.")
