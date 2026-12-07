"""Antigravity's session log: ``~/.gemini/antigravity/brain/<conversation_id>/.system_generated/logs/transcript.jsonl``.

The whole of what makes this host Antigravity. Everything the bridging task does
with these records is host-agnostic and lives in :mod:`memu.hosts.bridging`.

Antigravity writes one directory per conversation under
``~/.gemini/antigravity/brain/`` and stores two JSONL files under
``.system_generated/logs/``: a compact ``transcript.jsonl`` and a verbatim
``transcript_full.jsonl``. Discovery intentionally selects only
``transcript.jsonl`` so conversations are never double-mined, and derives the
session id from the enclosing ``<conversation_id>`` directory rather than the
shared filename stem.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import ClassVar

from memu.hosts.base import RecordKind, TranscriptSource

SESSION_DIR = "~/.gemini/antigravity/brain"

_TRANSCRIPT_FILENAME = "transcript.jsonl"
_LOGS_DIR = ".system_generated"


class AntigravityTranscriptSource(TranscriptSource):
    """Antigravity writes one JSON object per line, typed by ``type``.

    - ``USER_INPUT`` with non-empty ``content`` is a user turn (``MESSAGE``).
    - ``PLANNER_RESPONSE`` with non-empty ``content`` is an assistant reply
      (``MESSAGE``); when it carries ``tool_calls`` without reply text it is a
      tool invocation (``TOOL``).
    - ``GENERIC`` emitted with ``source == "MODEL"`` and non-empty ``content``
      carries tool execution results (``TOOL``).
    - ``SYSTEM_MESSAGE``, ``ERROR_MESSAGE``, ``CHECKPOINT``, and malformed
      records are noise (``OTHER``).
    """

    name: ClassVar[str] = "antigravity"

    def __init__(self, session_dir: str | Path = SESSION_DIR) -> None:
        self._root = Path(os.path.expanduser(str(session_dir)))

    def root(self) -> Path:
        return self._root

    def discover(self) -> list[Path]:
        """Find compact ``transcript.jsonl`` logs only, newest-modified first."""
        root = self.root()
        if not root.is_dir():
            return []
        files = [path for path in root.glob(f"*/{_LOGS_DIR}/logs/{_TRANSCRIPT_FILENAME}") if path.is_file()]
        files.sort(key=lambda path: path.stat().st_mtime, reverse=True)
        return files

    def session_id(self, path: Path) -> str:
        """Use the enclosing ``<conversation_id>`` directory name as session id."""
        if path.name == _TRANSCRIPT_FILENAME and len(path.parents) >= 3:
            return path.parents[2].name
        return path.stem

    def classify(self, record: str) -> RecordKind:
        try:
            entry = json.loads(record)
        except json.JSONDecodeError:
            return RecordKind.OTHER
        if not isinstance(entry, dict):
            return RecordKind.OTHER

        typ = entry.get("type")

        if typ == "USER_INPUT":
            content = entry.get("content")
            if isinstance(content, str) and content.strip():
                return RecordKind.MESSAGE
            return RecordKind.OTHER

        if typ == "PLANNER_RESPONSE":
            content = entry.get("content")
            if isinstance(content, str) and content.strip():
                return RecordKind.MESSAGE
            tool_calls = entry.get("tool_calls")
            if isinstance(tool_calls, list) and any(
                isinstance(call, dict) and isinstance(call.get("name"), str) for call in tool_calls
            ):
                return RecordKind.TOOL
            return RecordKind.OTHER

        if typ == "GENERIC" and entry.get("source") == "MODEL":
            content = entry.get("content")
            if isinstance(content, str) and content.strip():
                return RecordKind.TOOL
            return RecordKind.OTHER

        return RecordKind.OTHER

    def timestamp(self, record: str) -> str | None:
        """Antigravity stamps records with ISO-8601 ``created_at``."""
        try:
            entry = json.loads(record)
        except json.JSONDecodeError:
            return None
        if not isinstance(entry, dict):
            return None
        for key in ("created_at", "timestamp"):
            value = entry.get(key)
            if isinstance(value, str):
                return value
        return None
