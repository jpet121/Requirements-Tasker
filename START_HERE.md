# Requirements Tasker

This folder turns your request and evidence into a reviewed requirements handoff.
It supports procedures, reports, analysis, collections, and software. Python 3.10+
is required for controls; an agent or person performs the evidence-based drafting
and review. The controls do not automatically generate requirements.

## Use with Codex

Open this folder in Codex, then use one of these exact instructions:

- **Start:** `Read TASKER.md and start a new run. My request: <your request>.`
- **List:** `Read TASKER.md and list existing runs. Do not change anything.`
- **Resume:** `Read TASKER.md and resume run <run-id> from its checkpoint.`

Example: `Read TASKER.md and start a new run. My request: Define requirements for a monthly household spending report from bank CSVs. Preserve uncertain categories and exclude investment advice.`

If starting finds existing runs, the agent first shows IDs and next actions, then
offers Archive, Delete, Keep, or Cancel. Archive and Delete require your selection
and a separate confirmation of the exact preview. Keep starts alongside all runs.
Cancel leaves everything unchanged. No real runs are created by the build tests.

## Direct controls (PowerShell)

From this folder, run (the installed Windows launcher is `py`; on systems without
that launcher use a working Python 3.10+ executable):

```powershell
py .\scripts\tasker.py list
py .\scripts\tasker.py start --request "Define requirements for a monthly household spending report" --title "Monthly spending"
py .\scripts\tasker.py resume --id <run-id>
```

For a longer request, save a text file and use `--request-file <path>` instead of
`--request`. Repeat `--input <file-or-folder>` for supplied material. Files and
folders are copied into the run; the original source is inventoried separately.
These commands initialize or inspect work. Continue in Codex using the instructions
above to perform both passes. `resume` prints the state, applicable decisions,
changes, and reading route; it does not redo or modify completed work.

When active runs exist, a bare `start` returns a menu without creating anything.
Repeat the same command with `--action keep`, or `--action cancel`. For cleanup:

```powershell
py .\scripts\tasker.py start --request "New request" --action archive --ids <run-id>
# Read the preview. Only after owner confirmation, repeat with its token:
py .\scripts\tasker.py start --request "New request" --action archive --ids <run-id> --confirm <token>
```

Use `--action delete --ids <run-id>` for selected Delete, or explicitly
`--action delete --all` for Delete All. Multiple IDs follow `--ids` separated by
spaces. Tokens bind the request, inputs, action, selected IDs, and contents. All
means only IDs in that preview. Tokens expire after 24 hours. Changed contents
require a fresh preview. If any selected run is preserved or fails verification,
the new run is not started; the result explains each selection. Safely retry the
same confirmation after an interruption. Cancel by omitting confirmation and
using `--action cancel`; a preview alone removes nothing.

## Checkpoint, recovery, and rebuild

After editing a run, use (the agent follows the stage completion checks first):

```powershell
py .\scripts\tasker.py checkpoint --id <run-id> --stage review --completed "First draft saved" --pending "Fresh review" --next "Collect independent observations"
py .\scripts\tasker.py checkpoint --id <run-id> --stage complete --output REQUIREMENTS.md --completed "Review and repair complete" --next "Owner review, then solution selection"
```

Use `--decision-ref <entry-id>` only for changes explained by an existing root or
run decision entry. Unexplained changes remain in the state audit even after a
checkpoint. `--review-complete`, `--user-validated`, and `--owner-approved` record
separate claims; supply `--evidence <text>` when asserting any of them. Never infer
validation or approval from a completed review. A complete stage requires review
evidence and a nonempty authoritative output.
Reopening a complete run resets its current review/validation/approval claims;
prior evidence remains in history. Assert a claim again only with new evidence.

Recover a verified archive to a **new** run ID:

```powershell
py .\scripts\tasker.py recover --archive <filename.zip>
```

The recovered content is compared with the archive before a new management ID
is assigned; the recovery receipt records both inventories. Never edit a ZIP to
repair a run; recover it and log the correction.

If a crashed process left `.control/write.lock`, `unlock` reports the lock.
`py .\scripts\tasker.py unlock --confirm <lock-token>` removes it only if the
recorded local process is no longer alive. Foreign-host locks need operator
investigation and remain protected. A live lock is never overridden.

To install/reapply from this copy into another folder:

```powershell
py .\scripts\scaffold.py --target "C:\path\Requirements Tasker"
```

Scaffold adds missing program files only. Existing files, decisions, inputs,
runs, and archives are preserved. Differing program files are reported for manual
reconciliation; nothing is silently reset. To update this folder, run scaffold
from a reviewed newer copy with this folder as the target.

Run the isolated scripted checks with `py .\scripts\test_controls.py`.
See `docs/VERIFICATION.md` for actual build results and limitations.

## Debug and learning upgrade

Fresh requirements prompt:
> Read TASKER.md and start a new requirements run. My request and sources are: <provide them>. Preserve IDs, source meaning and exclusions. Use relevant experts and fresh source-first reviews, debug observed defects, and consider only applicable current lessons as advisory checks. Deliver REQUIREMENTS.md; do not select a solution or build the proposed product.

Debug prompt:
> Read TASKER.md and debug this requirements issue in run <id>: <expected versus observed>. Preserve sources/IDs, verify the correction with distinguishing examples, and keep unaffected work moving. Promote a reusable lesson only if it adds value and receives independent review.

Direct commands (Windows `py -3`, Debian `python3`, Python 3.10+):
```text
py -3 scripts/tasker.py debug --id <run-id> --action status
py -3 scripts/tasker.py lessons --action list
py -3 scripts/tasker.py lessons --id <run-id> --action match --facts facts.json
py -3 scripts/tasker.py review --id <run-id> --action status
```
docs/RECORDS.md has exact JSON fields/commands. New runs keep REQUIREMENTS.md as
the authoritative handoff; debug evidence and local lesson uses live in that run.
The shared sanitized registry is learning/lessons.json, starting empty. It is
advisory and supplies no new source authority. Conflicting practices can coexist
with explicit applicability and local exceptions; cases/operators/units stay intact.

Your existing runs, decisions, archives and old review ledgers are preserved.
Read-only Resume reports historical flags separately from current_claims. Legacy
mechanical quality is unverified, not failed, and does not demand a rewrite.
Explicit review prepare begins new quality evidence in quality-access.json without
overwriting access.json. Historical progress checkpoints remain usable; assert new
review/validation/approval only after explicit quality review and actual evidence.

Archive remains verified before its active copy is removed; explicitly confirmed
Delete is permanent. Deleting supporting evidence can make a lesson unavailable;
valid archived context/evidence remains usable. Fresh scaffold installs seed an
empty registry rather than copying learned private data. No app, API provider,
automatic model training or publication is added. See docs/VERIFICATION.md
for current checks, historical observations and their limits.
