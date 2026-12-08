import asyncio
import logging
import os
from collections import defaultdict, deque

from pytgcalls import PyTgCalls
from pytgcalls.types import MediaStream, StreamEnded

from downloader import Track

log = logging.getLogger(__name__)


class MusicPlayer:
    def __init__(self, assistants):
        # Each item is (Pyrogram client, PyTgCalls instance).
        self.assistants = assistants
        self.queues = defaultdict(deque)
        self.current = {}
        self.chat_assistant = {}
        self.locks = defaultdict(asyncio.Lock)
        self._assistant_index = 0

        for _, calls in self.assistants:
            calls.on_update()(self._make_update_handler())

    def _make_update_handler(self):
        async def on_update(_, update):
            if isinstance(update, StreamEnded):
                chat_id = getattr(update, "chat_id", None)
                if chat_id is not None:
                    await self.play_next(chat_id, ended=True)
        return on_update

    def _get_assistant(self, chat_id):
        if chat_id not in self.chat_assistant:
            index = self._assistant_index % len(self.assistants)
            self.chat_assistant[chat_id] = index
            self._assistant_index += 1
        return self.assistants[self.chat_assistant[chat_id]][1]

    async def add(self, chat_id: int, track: Track):
        async with self.locks[chat_id]:
            if chat_id in self.current:
                self.queues[chat_id].append(track)
                return False, len(self.queues[chat_id])
            self.queues[chat_id].appendleft(track)
        await self.play_next(chat_id)
        return True, 0

    async def play_next(self, chat_id: int, ended: bool = False):
        async with self.locks[chat_id]:
            # Concurrent /play requests can both reach this method before the
            # first stream starts. Never replace a stream unless it has ended.
            if not ended and chat_id in self.current:
                return
            if ended:
                old = self.current.pop(chat_id, None)
                if old:
                    self._remove_file(old)

            if not self.queues[chat_id]:
                if not ended and chat_id in self.current:
                    return
                calls = self._get_assistant(chat_id)
                try:
                    await calls.leave_call(chat_id)
                except Exception:
                    pass
                self.current.pop(chat_id, None)
                self.chat_assistant.pop(chat_id, None)
                return

            track = self.queues[chat_id].popleft()
            calls = self._get_assistant(chat_id)
            try:
                await calls.play(chat_id, MediaStream(track.file_path))
                previous = self.current.get(chat_id)
                self.current[chat_id] = track
                if previous:
                    self._remove_file(previous)
            except Exception:
                log.exception("Could not start playback in chat %s", chat_id)
                self._remove_file(track)
                # Try the next queued track after releasing this lock.
                asyncio.create_task(self.play_next(chat_id))
                raise

    @staticmethod
    def _remove_file(track):
        try:
            if track and os.path.isfile(track.file_path):
                os.remove(track.file_path)
        except OSError:
            log.warning("Could not remove audio file: %s", track.file_path)

    async def pause(self, chat_id: int):
        await self._get_assistant(chat_id).pause(chat_id)

    async def resume(self, chat_id: int):
        await self._get_assistant(chat_id).resume(chat_id)

    async def skip(self, chat_id: int):
        async with self.locks[chat_id]:
            old = self.current.pop(chat_id, None)
            if old:
                self._remove_file(old)
            calls = self._get_assistant(chat_id)
            try:
                await calls.leave_call(chat_id)
            except Exception:
                pass
        await self.play_next(chat_id)

    async def stop(self, chat_id: int):
        async with self.locks[chat_id]:
            old = self.current.pop(chat_id, None)
            if old:
                self._remove_file(old)
            while self.queues[chat_id]:
                self._remove_file(self.queues[chat_id].popleft())
            calls = self._get_assistant(chat_id)
            try:
                await calls.leave_call(chat_id)
            except Exception:
                pass
            self.chat_assistant.pop(chat_id, None)

    def queue_text(self, chat_id: int) -> str:
        lines = []
        current = self.current.get(chat_id)
        if current:
            lines.append(f"▶️ Now playing: {current.title}")
        upcoming = list(self.queues[chat_id])
        if upcoming:
            lines.append("⏭️ Up next:")
            lines.extend(f"{i}. {track.title}" for i, track in enumerate(upcoming, 1))
        return "\n".join(lines) if lines else "The queue is empty."
