# Local data and public distribution

This source package ships an empty decision template and empty lesson registry,
plus fictional examples. It excludes used runs, source inputs, archives, control
journals, historical verification, transcripts, attachments and private checkpoints.

During use your local files can contain sensitive requests, decisions, original
inputs and reviewer evidence. Sync folders can copy them elsewhere; an AI client's
data handling applies when you give it access. There is no built-in analytics,
LLM API call or automatic publication. Python controls need no network.

Never upload a used Desktop folder. Use PUBLIC_FILES.json and the source scanner
before staging/publishing; the packager copies only that exact reviewed allowlist.
It rejects known runtime paths, unsafe links, common secret patterns, a populated
decision log or a learned registry. This is a guard, not a privacy certification.
Git ignore rules cannot erase files already committed. Review every staged change.

The root DECISIONS.md and learning/lessons.json in Git are empty distribution
templates. Locally changed copies are working data and the publication check will
reject them. Archive stores private run bytes; permanent Delete can remove evidence
needed for an accepted lesson. Keep independent backups appropriate to your data.
