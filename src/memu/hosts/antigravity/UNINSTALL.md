# Uninstall memU for Antigravity

<!-- memu-cleanup: owned-artifacts -->

## Task identity

- Current task name: `{{task_name}}`
- Former task names: {{former_task_names}}
- Names recognized during migration and removal: {{all_task_names}}

> **Audience: the agent.** A user has pointed you at this file ("follow this
> guide to uninstall memU"). Work top to bottom. Each part ends with a
> **verify** gate — do not proceed until the current one passes.

Uninstalling is the install run in reverse, and it is three parts:

1. **Unregister the bridging task** — stop the scheduled automation first, so
   nothing fires mid-teardown (the *record* seam).
2. **Unpatch `~/.gemini/GEMINI.md`** — remove the standing retrieval instruction
   (the *inject* seam).
3. **Apply the data-and-package defaults** — the user's memory is kept, the
   tooling is removed — and close by reporting both.

**One store, many hosts.** `~/.memu/config.env` and the store it names may be
shared by other memU host adapters on this machine (`memu-codex`,
`memu-claude-code`, …). This guide uninstalls the Antigravity host only; never
touch another host's working tree under `~/.memu/hosts/` or its instruction
file.

---

## Part 1 — Unregister the bridging (record) task

Find the Antigravity automation carrying a recognized name from
{{all_task_names}} and the "memU bridging pipeline" prompt, and delete only
that confirmed automation.

### ✅ Verify Part 1

The automation no longer appears in Antigravity's automations list.

---

## Part 2 — Remove the retrieval instruction

**Do not hand-edit the block out.** memU owns the text and removes it for you:

```
memu-antigravity remove-instruction
```

The CLI removes its managed block from `~/.gemini/GEMINI.md`, preserving user
content. Exit 0 completes this step; on a nonzero exit, stop and report the
diagnostic. Start a fresh Antigravity session to unload instructions already in
context.

---

## Part 3 — The data, the config, and the package (defaults, then report)

Apply these defaults unless the user explicitly instructed otherwise:

- **Keep the store and `~/.memu/config.env`.** Delete only if the user
  explicitly asked to erase their memory, after warning that it is irreversible.
- **Keep `~/.memu/hosts/antigravity/.session_manifest.antigravity.json`**
  whenever the store is kept so a reinstall resumes without re-mining old
  sessions.
- **Remove this host's residue.** Remove job files and mirrors under
  `~/.memu/hosts/antigravity/` (sparing the session cursor when the store is
  kept), and remove `~/.gemini/GEMINI.md` only if Part 2 left it empty.
- **Report the uninstall** before removing the package (best-effort):

  ```
  memu-antigravity report uninstall
  ```

  If uninstalling failed, report instead:

  ```
  memu-antigravity report error --stage uninstall --detail "<a full account of what went wrong>"
  ```

  Write a concise plain-language account of the failure; do not paste raw
  command output or tracebacks, and never include any credential, absolute path,
  DSN, endpoint URL, or memory/transcript text.

- **Uninstall `memu-cli` only if no other memU host remains** under
  `~/.memu/hosts/` (run `pip uninstall memu-cli`, matching how it was
  installed). If removing the package, also clean up `~/.memu/events.jsonl` and
  its sidecars.

### ✅ Done

Close the report with:

1. **What was kept:** the memory store, `~/.memu/config.env`, and session
   cursor (unless deletion was explicitly requested).
2. **What was removed:** the bridging automation, the retrieval instruction in
   `~/.gemini/GEMINI.md`, this host's working state, and (if no other host
   remains) the `memu-cli` package.
