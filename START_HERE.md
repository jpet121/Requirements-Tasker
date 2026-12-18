# Use Requirements Tasker

Open this folder in a capable file-access agent.
Supply your request and relevant sources.
Use Python 3.10+ for managed controls; use the agent or a person for drafting and judgment.

## Copy a request

**Start:**
> Read TASKER.md. Start a requirements run for this request: <request and sources>.
> Preserve IDs and exclusions. Deliver reviewed REQUIREMENTS.md; stop before solution selection.

**List:**
> Read TASKER.md. List existing runs without changing anything.

**Resume:**
> Read TASKER.md. Resume run <run-id> with --summary. Apply operative decisions and inspect changed inputs before continuing.

**Debug:**
> Read TASKER.md. Debug run <run-id>: <expected and observed results>. Preserve sources and verify the correction.

Find working files under runs/<run-id>/.
Read REQUIREMENTS.md for the revised handoff and TRACEABILITY.md for source/status mapping.
Keep actual approval separate from completed review.

## Run controls

Run commands from this folder.
Use `py -3` on Windows or `python3` on Debian.

```text
py -3 scripts/tasker.py list
py -3 scripts/tasker.py start --request "Define requirements for a recurring checklist"
py -3 scripts/tasker.py resume --id <run-id> --summary
py -3 scripts/tasker.py --help
```

Resume without `--summary` for full history and decisions.
For all paths add `--group-changes` or `--all-changes` to the summary. Grouped output replaces the flat list. Join each directory and filename with /, omitting the separator for the empty root. Sort by path to recover flat order.
Review all changes before resuming work. Saved stage and flags never establish current approval.
Use --request-file for UTF-8 request bytes and repeat --input for supplied files or folders.
When active runs exist, choose Archive, Delete, Keep, or Cancel after reviewing their IDs and next actions.
Preview exact Archive/Delete contents, then separately confirm that action and scope.
Repeat the unchanged command with its --confirm token only after actual owner confirmation.
Use --action keep to start alongside preserved runs; use --action cancel to leave work unchanged.
Keep external copies outside the managed cleanup scope.

## Save and recover

```text
py -3 scripts/tasker.py checkpoint --id <run-id> --stage review --completed "Draft saved" --next "Obtain fresh review"
py -3 scripts/tasker.py recover --archive <filename.zip>
py -3 scripts/scaffold.py --target "path/to/Requirements Tasker"
```

Supply a nonempty authoritative output and actual evidence before asserting completion or assurance.
Use --decision-ref only for an actual applicable decision entry.
Inspect unlock before confirming release of a dead local lock; investigate live or foreign locks separately.
Copy the complete folder to move existing work; recreate the destination's Python environment as needed.
Use scaffold for a clean installation or preservation-aware comparison, rather than overwriting user edits.
For quality commands follow [record formats](docs/RECORDS.md).
For maintenance consult [the file map](docs/FILES.md).
Follow [verification](BUILD_VERIFICATION.md) for current source checks and evidence limits.
