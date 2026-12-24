# Requirements Tasker

Turn a request into testable acceptance criteria for requirements review.

## Start a workspace

Use Python 3.10 or later. From a fresh checkout, run the following commands.

```sh
python -B scripts/scaffold.py --target .
python -B scripts/tasker.py list
```

A new workspace lists no active runs. Keep run data, lessons and archives private.

Run `python scripts/tasker.py start --request "Your request"` here. Add --input FILE for each source. Keep each run in its own directory. Use list to find it. Add --action keep to work alongside another run.

Use [the operating guide](TASKER.md) for drafting, review and handoff. See [controls](START_HERE.md) before archiving or deleting work.

For a read-only preview, save brief.json in the selected run and execute `python scripts/brief.py --id ID`.

```json
{"scope":"Retention","excluded":"Backups","needs":[["R1","REQUEST.md","3 days","Keep records for 3 days","a new record","read after 2 days","record available"]],"pending":[]}
```

Each row contains an ID, inventoried text file, exact passage, obligation, initial state, action and expected result. Check the actual evidence and exceptions before adopting the preview. Keep final approval separate.
