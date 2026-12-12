# Requirements Tasker

**Turn your request and evidence into requirements you can review, reuse and hand off.**

I want the simplest complete solution to a real need. First I need a clear record
of what the result must do, its boundaries and how success will be recognized.
Otherwise an AI can confidently build the wrong thing or turn an assumption into
a requirement.

This is a folder-first requirements workflow with source traceability, fresh
review, bounded debugging and scoped learning. A capable AI agent or person does
the interpretation. Python handles repeatable run, evidence and recovery controls.
It does not automatically generate requirements or call an LLM API.

[Start here](START_HERE.md) · [Human controls](docs/HUMAN-FIRST.md) ·
[Example handoff](examples/REQUIREMENTS.md) · [Verification](docs/VERIFICATION.md) ·
[Privacy](docs/PRIVACY.md) · [CI](https://github.com/jpet121/Requirements-Tasker/actions)

## Get started

Download the latest source ZIP or clone this repo. Install Python 3.10 or newer.
Open a terminal in this folder and initialize its empty runtime directories:

```sh
python -B scripts/scaffold.py --target .
python -B scripts/tasker.py list
```

Expected first result: `{"active_runs": []}` (formatted across lines).
On Windows use `py -3 -B` if needed; on Debian use `python3 -B`.
No package installation, API key or account is needed for these controls.

Point your agent at the extracted folder and paste:

```text
Read TASKER.md and start a new requirements run.
My request and sources are: <describe the need or provide the files>.
Preserve source meaning, requirement IDs, acceptance criteria and exclusions.
Use relevant experts and fresh source-first reviewers. Debug observed defects;
use applicable current lessons as advisory questions and checks.
Deliver REQUIREMENTS.md. Do not select a solution or build the proposed product.
```

Developed requirements do not need a new discovery interview. Resolve consequential
gaps, preserve settled work and continue independent work while questions are open.
The new task's files live in `runs/<run-id>/`. REQUIREMENTS.md is the authoritative
handoff; DRAFT.md, TRACEABILITY.md and review records preserve its reasoning/history.
The [fictional example](examples/REQUIREMENTS.md) shows the output form. A scaffold
is setup, not a finished requirements document.

## Keep the human in control

| Situation | Behavior |
|---|---|
| Old work exists | Start shows Archive / Delete / Keep / Cancel; the owner chooses |
| Archive selected work | Verify readable ZIP, inventory and hashes before active removal |
| Delete selected or all active runs | Exact preview and confirmation; permanent deletion, no hidden archive |
| Keep or Cancel | Keep old work alongside a new run, or stop without cleanup |
| Work stops | Resume the exact run; preserve state and explain changed files |
| Requirements change | Keep IDs/history, distinguish actual owner decisions from agent choices |
| Review concludes | Separate reviewed evidence, actual user validation and owner approval |

Confirmation binds the exact action, inputs and selected contents, expires after
24 hours and rejects late edits. Shared lessons, code and existing archives stay
outside selected active deletion. Verified archives can be recovered to new IDs.
Deletion can make a lesson's supporting evidence unavailable. See
[human controls](docs/HUMAN-FIRST.md) and [commands](START_HERE.md).

## Debug and learn without drifting

Record expected versus observed behavior, linked IDs, evidence, hypotheses versus
confirmed cause and actual correction checks. Investigation rounds are bounded;
renamed/copied proof is not new evidence. A fix can finish without global promotion.

Lessons retain applicability, exclusions, contributors, conflicts and review evidence.
Exact identities preserve symbols and case: C++, C#, <, >, Pa and pa are distinct.
Duplicates and stale evidence are checked; semantic similarity is a review hint.
Every evidence contributor is excluded from accepting their changed canonical
lesson. Accepted context remains bound through active and archived reuse.

Fresh reviewers save an independent first reading before draft or lesson release.
Reopening starts a new review cycle; old claims cannot silently revive. Routine
notes permit actual original-reviewer rechecks; material owner scope changes need
preserved source amendments and new independent interpretation. Existing legacy
records remain historical, not automatically failed or newly verified.

**A lesson improves a question or check. Current requests, evidence and actual
owner decisions establish requirements.** Memory cannot add an unsupported field,
threshold, architecture or business case.

[Debug and learning](docs/DEBUG-LEARNING.md) · [Record formats](docs/RECORDS.md)

## Why folders and files?

Chat is useful for describing work. Files retain sources, decisions, current outputs
and checkpoints for a later chat or compatible agent. Python performs safe mechanics;
it is not a connector required simply to let an LLM read a folder. Another agent still
needs filesystem access and real tools/permissions. Copying files grants none.

Selective stage reading and saved decisions can reduce repeated explanation and
reconstruction. Savings depend on actual reads and retries; this project claims no
fixed token-saving percentage or enforced provider token budget.

This is Step 2: requirements and boundaries. It hands off to solution selection.
The eventual result might be a document, procedure, workbook, script or app; this
tool does not choose/build that result prematurely.

## Evidence and boundaries

The private build and fresh senior review exercised 86 synthetic control tests.
This public edition adds privacy/package checks; current platform results are in
[Actions](https://github.com/jpet121/Requirements-Tasker/actions) and release notes.
Tests cannot prove truthful agent execution, complete semantic judgment or owner
identity. Separate contexts are real only when the operator actually creates them;
unavailable freshness remains unverified. Native Debian desktop use is not claimed
as locally tested. Read [verification](docs/VERIFICATION.md).

The public tree contains no personal requests, transcripts, working decisions,
learned entries, run history, archives or private checkpoints. An allowlist-based
packager and source scanner enforce the reviewed distribution boundary.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT license](LICENSE)

Keywords: requirements engineering, folder-first workflow, source traceability,
human review, bounded debugging, scoped learning, context engineering, Python CLI,
fresh reviewers, resumable work, Windows, Debian.
