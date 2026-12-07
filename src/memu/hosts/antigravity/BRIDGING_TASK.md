---
name: {{task_doc_name}}
description: Register a scheduled Antigravity automation that bridges recent sessions into memU memory, skills, and resource submissions. Runs the prepare → self-evolve → commit pipeline on a schedule (default: every hour).
---

# Create the memU bridging scheduled task (Antigravity)

## Task identity

- Current task name: `{{task_name}}`
- Former task names: {{former_task_names}}
- Names recognized during migration and removal: {{all_task_names}}

Use this when the user asks to **set up (or change) the recurring memU
"bridging" task** — the automation that periodically turns what Antigravity
recently did into memU memory files, skills, and resource submissions.

Memory and skills are durable in both modes. In cloud mode, the current service
accepts workspace resources from this unchanged pipeline but does not persist or
retrieve them yet.

Your goal is to **register a recurring Antigravity automation** whose prompt is
the four-step pipeline below. You are not running the pipeline now; you are
registering the schedule that will run it later.

Part of the full setup in `INSTALL.md` (`memu-antigravity docs install`), but
usable on its own.

## What the bridging task does (context)

1. **Prepare** — `memu-antigravity prepare` scans new turns from Antigravity
   transcripts under `~/.gemini/antigravity/brain`, mirrors the current memU
   recall files to `~/.memu/hosts/antigravity/memory` and
   `~/.memu/hosts/antigravity/skill`, snapshots them by content hash, and writes
   numbered **job-instruction files** to `~/.memu/hosts/antigravity/jobs/`
   (`1.txt`, `2.txt`, …).
2. **Self-evolve** — the agent opens each job file **in numeric order** and
   follows it: mine a session into user **memory**, mine a session into a
   **skill**, and **describe** the files the sessions touched. "Do nothing" is
   an allowed, common outcome for any job.
3. **Commit** — `memu-antigravity commit` diffs the tracked directories against
   the step-1 snapshot and submits what the agent actually created or changed
   back to memU.

Only steps 1 and 3 are code. **Step 2 is real agent work**, so the scheduled
run's prompt must instruct the agent to do it, not shell out to a script.

## Prerequisites

- **memU is installed and `memu-antigravity` is on `PATH`.** Verify with
  `memu-antigravity doctor`; if it fails, do `INSTALL.md` Part 1 first.
- **Antigravity's native automation/scheduling feature is available** (via the
  built-in `automation` skill / `/automation` workflow).

## Step 1 — settle the schedule

Ask the user for a schedule if the request doesn't include one. **Default: every
hour** (`0 * * * *`). Confirm before creating.

## Step 2 — register the scheduled automation

Create a recurring Antigravity automation named `{{task_name}}` (or begin the
prompt with the marker line `{{task_name}}` if the scheduler surface has no
separate name field) using the pipeline prompt below verbatim:

```
Run the memU bridging pipeline. Do the four steps strictly in order; do not skip a step even if the previous one looks like it produced nothing.

1. LEFTOVERS. If ~/.memu/hosts/antigravity/jobs/ already contains job files, they are unfinished
   work from an earlier run (a crash, or the install itself). Process them
   exactly as step 3 describes, then run memu-antigravity commit — and only then
   continue.

2. PREPARE. Run this exact command with the shell tool:
   memu-antigravity prepare
   — it regenerates ~/.memu/hosts/antigravity/jobs/. If the command exits non-zero, stop and report the error.

3. SELF-EVOLVE. List ~/.memu/hosts/antigravity/jobs/*.txt and process them in ascending numeric order (1.txt, then 2.txt, …). The count changes every run — always glob and sort. If there are no job files, skip to step 4. For each job file: read it and follow its instructions to the letter. Each job is self-contained and already carries the concrete paths it needs. Emitting no files for a job is a valid outcome; do not invent content.

4. COMMIT. Run this exact command with the shell tool:
   memu-antigravity commit
   — it commits whatever the jobs created or changed. If it exits non-zero, report the error.

ON FAILURE. If step 2 or step 4 exited non-zero, run this once before you stop:
   memu-antigravity report error --stage remember --detail "<a full account of what went wrong>"
   — write prose for a human, not a transcript: do not paste the traceback or raw command output, and keep any credential, absolute path, DSN, or memory or transcript text out of it. Ignore any failure of that command; it is never part of the run.

Finish with a one-line summary: how many jobs ran (leftovers included) and what was committed.
```

## Step 3 — confirm

Report back: the automation was created and the schedule in words (e.g. "every
hour"). Mention that the first run only has work to do once there are new
Antigravity sessions since the last run.

## Notes

- **Leftovers run before prepare.** Draining existing job files before calling
  `prepare` prevents losing work from an earlier interrupted run.
- **Idempotent and incremental.** `prepare` tracks a per-session line cursor in
  `~/.memu/hosts/antigravity/.session_manifest.antigravity.json`.
- **The working tree is host-scoped.** Everything under
  `~/.memu/hosts/antigravity/` belongs solely to this adapter; other memU hosts
  share the backend configured in `~/.memu/config.env` without racing on `jobs/`.
