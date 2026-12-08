import logging

from pyrogram import filters
from config import SUDO_USERS, LOG_GROUP_ID
from downloader import download_track

log = logging.getLogger(__name__)


def register_handlers(bot, player):
    async def allowed(message):
        user = message.from_user
        if not user:
            return False
        if user.id in SUDO_USERS:
            return True
        try:
            member = await bot.get_chat_member(message.chat.id, user.id)
            return str(member.status).lower().split(".")[-1] in ("administrator", "owner")
        except Exception:
            return False

    @bot.on_message(filters.command("start") & filters.private)
    async def start(_, message):
        await message.reply_text("🎧 **Ruchi Music is online!**\nUse /help for commands.")

    @bot.on_message(filters.command("help"))
    async def help_cmd(_, message):
        await message.reply_text(
            "**Ruchi Music**\n"
            "/play <song or URL> — play audio\n/pause — pause\n/resume — resume\n"
            "/skip — skip\n/stop — stop and clear\n/queue — show queue\n"
            "/ping — check bot\n/stats — sudo status\n/broadcast <text> — sudo broadcast\n\n"
            "An assistant user account must be in the group and allowed to manage voice chats."
        )

    @bot.on_message(filters.command("play") & filters.group)
    async def play_cmd(_, message):
        if not await allowed(message):
            return await message.reply_text("Only group admins and sudo users can play music.")
        if len(message.command) < 2:
            return await message.reply_text("Usage: /play song name or URL")
        status = await message.reply_text("🔎 Preparing audio...")
        try:
            who = message.from_user.mention if message.from_user else "Unknown"
            track = await download_track(" ".join(message.command[1:]), who)
            started, position = await player.add(message.chat.id, track)
            if started:
                await status.edit_text(f"▶️ **Started:** {track.title}\nRequested by {who}")
            else:
                await status.edit_text(f"➕ **Queued:** {track.title}\nPosition: {position}")
        except Exception as exc:
            log.exception("Play failed")
            await status.edit_text(f"❌ Playback error: {str(exc)[:500]}")

    @bot.on_message(filters.command(["pause", "resume", "skip", "stop"]) & filters.group)
    async def controls(_, message):
        if not await allowed(message):
            return
        command = message.command[0].lower()
        try:
            if command == "pause":
                await player.pause(message.chat.id)
                reply = "⏸️ Paused."
            elif command == "resume":
                await player.resume(message.chat.id)
                reply = "▶️ Resumed."
            elif command == "skip":
                await player.skip(message.chat.id)
                reply = "⏭️ Skipped."
            else:
                await player.stop(message.chat.id)
                reply = "⏹️ Stopped and cleared the queue."
            await message.reply_text(reply)
        except Exception as exc:
            await message.reply_text(f"Could not {command}: {str(exc)[:300]}")

    @bot.on_message(filters.command("queue") & filters.group)
    async def queue_cmd(_, message):
        await message.reply_text(player.queue_text(message.chat.id))

    @bot.on_message(filters.command("ping"))
    async def ping(_, message):
        await message.reply_text("🏓 Ruchi Music is alive!")

    @bot.on_message(filters.command("stats") & filters.user(list(SUDO_USERS)))
    async def stats(_, message):
        await message.reply_text(
            f"Active chats: {len(player.current)}\n"
            f"Queued tracks: {sum(map(len, player.queues.values()))}\n"
            f"Assistant accounts: {len(player.assistants)}"
        )

    @bot.on_message(filters.command("broadcast") & filters.user(list(SUDO_USERS)))
    async def broadcast(_, message):
        if not LOG_GROUP_ID:
            return await message.reply_text("Set LOG_GROUP_ID in .env first.")
        if len(message.command) < 2:
            return await message.reply_text("Usage: /broadcast message")
        try:
            await bot.send_message(LOG_GROUP_ID, " ".join(message.command[1:]))
            await message.reply_text("Sent.")
        except Exception as exc:
            await message.reply_text(f"Broadcast failed: {str(exc)[:300]}")
