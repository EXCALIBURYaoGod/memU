"""The Antigravity host adapter — ``memu-antigravity``.

Binds ADR 0008's two seams onto Google Antigravity: *record* as a scheduled
bridging task over ``~/.gemini/antigravity/brain`` (see :mod:`memu.hosts.bridging`),
*inject* as a standing instruction in ``~/.gemini/GEMINI.md`` that points the
agent at the ``memu-antigravity retrieve`` command.
"""

from memu.hosts.antigravity.sessions import AntigravityTranscriptSource

__all__ = ["AntigravityTranscriptSource"]
