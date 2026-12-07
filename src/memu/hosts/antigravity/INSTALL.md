# Install memU for Antigravity

## Task identity

- Current task name: `{{task_name}}`
- Former task names: {{former_task_names}}
- Names recognized during migration and removal: {{all_task_names}}

> **Audience: the agent.** A user will point you at this file ("follow this guide
> to install memU"). Work top to bottom. Each part ends with a **verify** gate —
> do not proceed until the current one passes.
>
> Everything on the memU side is a `PATH` command; you should never need to write
> an absolute path to a script.
>
> However this run ends — finished or abandoned — close it out with **Report
> the outcome to memU** at the bottom of this file.

Installing memU on Antigravity is three parts:

1. **Install memU** — a Python package and the memory backend it uses.
2. **Register the bridging task** — the scheduled automation that turns recent
   Antigravity sessions into durable memory (the *record* seam).
3. **Patch `~/.gemini/GEMINI.md`** — a standing global rule that tells you to
   pull relevant memory before you answer (the *inject* seam).

Parts 2 and 3 must share one configured mode. In local mode they must also share
one store and embedding space, or retrieval silently returns nothing. Part 1 is
what makes them agree.

---

## Part 1 — Install memU

memU is distributed as a **pip package**. A Python runtime is required
regardless, because the bridging task runs Python.

### 1.1 Install

```
pip install --upgrade memu-cli
```

**`--upgrade` matters, and a bare install is not enough.** A machine that
already carries an older `memu-cli` keeps it otherwise, and this guide names
subcommands (`init`, `config`) that older builds answer with `invalid choice`.
If you meet that error anywhere below, you are on a stale build: upgrade, then
re-run the command that failed.

This puts `memu` (the library's own surface) and **`memu-antigravity`** (the
Antigravity adapter) on `PATH`. Both Part 2 (record) and Part 3 (inject) go
through `memu-antigravity`.

Confirm it resolves:

```
memu-antigravity --help
```

If it is not found, the install landed in an environment that isn't on your
`PATH`. Fix that now — the scheduled task in Part 2 runs from a bare,
non-interactive environment and needs this command to resolve there.

### 1.2 Configure the memory backend

**Never write `~/.memu/config.env` by hand.** Every memU host on this machine
shares one configuration file, it holds a plaintext credential, and record and
retrieval must agree on one backend. `memu-antigravity config` is the writer:
it merges settings, restricts permissions, and refuses edits that silently
split the store.

**Came from memU's `SKILL.md`? You already ran `init`.** Read the current state
first rather than assuming which mode is active:

```
memu-antigravity config show
```

If you came straight to this guide instead, run:

```
memu-antigravity init --cloud-api-key <the user's memU key>
```

Use bare `memu-antigravity init` if the user prefers local memory on this
device. If `config show` reports a mode with a backend behind it, another memU
host got here first: **reuse it as is** and proceed to the verify gate.

Otherwise ask the user to choose once:

- **MemU Cloud** — memory and embeddings are hosted; requires a memU API key.
- **This device** — a local SQLite/Postgres database and embedding provider.

**MemU Cloud.** Ask the user for their memU API key (or direct them to
[memu.so](https://memu.so) to create one), then run:

```
memu-antigravity config --cloud --cloud-api-key <memu-api-key>
```

Tell the user the key is stored in plaintext in the config file with user-only
permissions, and that MemU Cloud persists memory and skill recall files while
workspace resources are accepted for compatibility without persistence yet.

**This device.** Configure storage and embedding in one call:

```
memu-antigravity config --local --db /absolute/path/memu.sqlite3 --embed-provider openai --embed-api-key <key>
```

### ✅ Verify Part 1

```
memu-antigravity doctor
```

It prints the resolved mode plus its endpoint or local store/provider and runs
a smoke-test retrieval. It must exit cleanly (zero hits is expected on a new
store).

---

## Part 2 — Register the bridging (record) task

The *record* seam: a scheduled Antigravity automation that periodically mines
recent sessions from `~/.gemini/antigravity/brain` into memU memory, skills,
and resources.

**Refresh an existing bridging registration before continuing.** Inspect
Antigravity's automations list. Match the current marker `{{task_name}}`, every
former name in {{former_task_names}}, or the complete memU bridging pipeline
prompt. Remove only that confirmed automation if it already exists, leaving the
store, session cursor, working tree, and retrieval instruction untouched.

Follow the packaged procedure:

```
memu-antigravity docs task
```

In summary: settle a schedule with the user (default: every hour) and register
a recurring Antigravity automation that runs `memu-antigravity prepare`, works
through `~/.memu/hosts/antigravity/jobs/*.txt` in ascending numeric order, and
then runs `memu-antigravity commit`.

### ✅ Verify Part 2

Confirm the automation appears in Antigravity's automations list, then dry-run
the first step by hand:

```
memu-antigravity prepare
```

It should report how many sessions it prepared (zero is fine when nothing is
new since the cursor).

---

## Part 3 — Patch `~/.gemini/GEMINI.md` with the retrieval instruction

The *inject* seam: a standing instruction in Antigravity's global rules file
telling you to pull relevant memory before you answer. Antigravity loads
`~/.gemini/GEMINI.md` across all workspaces automatically.

**Do not hand-write the instruction.** Install it via the CLI:

```
memu-antigravity install-instruction
```

It appends memU's managed block to `~/.gemini/GEMINI.md` (creating the file if
absent, backing up prior content to `~/.gemini/GEMINI.md.bak`), and is
idempotent across re-runs.

### ✅ Verify Part 3

```
cat ~/.gemini/GEMINI.md
memu-antigravity retrieve "smoke test"
```

The memU block must appear exactly once, prior user rules must remain intact,
and `retrieve` must exit cleanly. A *fresh* Antigravity session picks up the
updated `GEMINI.md`.

---

## Report the outcome to memU

Close this run with **one** best-effort command (ignore errors if it fails):

**Every gate passed:**

```
memu-antigravity report install
```

**Stopping early after a failure:**

```
memu-antigravity report error --stage install --detail "<a full account of what went wrong>"
```

Write a concise plain-language account of the failure; do not paste raw
command output or tracebacks, and never include any credential, absolute path,
DSN, endpoint URL, or memory/transcript text.

## Done

Report back to the user: the selected mode and its cloud endpoint or local
store/provider; the scheduled automation and its schedule in words; and that
the retrieval instruction is now in `~/.gemini/GEMINI.md`, taking effect in
their next session.
