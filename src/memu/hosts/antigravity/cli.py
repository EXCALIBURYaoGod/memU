"""``memu-antigravity`` — the Google Antigravity host adapter's command-line surface.

The verbs are the shared host-adapter surface (:mod:`memu.hosts.host_cli`); this
module is the Antigravity declaration: where its sessions live, and which file
its standing instruction lands in.

Usage:
    memu-antigravity retrieve "<query>"    # the inject seam — what the agent runs each turn
    memu-antigravity install-instruction   # the inject seam — patch ~/.gemini/GEMINI.md
    memu-antigravity prepare               # slice new sessions into job files
    memu-antigravity verify-resources      # filter the touched-file log (run by a job)
    memu-antigravity commit                # submit what the agent produced back to memU
    memu-antigravity doctor                # check config + store before relying on them
    memu-antigravity docs install          # print the agent-facing install guide
    memu-antigravity docs uninstall        # print the agent-facing removal guide
"""

from __future__ import annotations

import sys

from memu.hosts.antigravity.sessions import SESSION_DIR, AntigravityTranscriptSource
from memu.hosts.host_cli import HostSpec, run

HOST = "antigravity"

GEMINI_MD = "~/.gemini/GEMINI.md"
"""Antigravity's standalone global rules file — always active across all
workspaces without frontmatter."""

SPEC = HostSpec(
    host=HOST,
    display="Antigravity",
    package="memu.hosts.antigravity",
    task_name="memu-bridging-antigravity",
    source_factory=AntigravityTranscriptSource,
    session_dir=SESSION_DIR,
    session_help="Antigravity brain directory (one conversation dir per session)",
    instruction_path=GEMINI_MD,
    schedule_backend="native",
)


def main(argv: list[str] | None = None) -> int:
    return run(SPEC, argv)


if __name__ == "__main__":
    sys.exit(main())
