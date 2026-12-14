# Verify the public source

Run checks from this folder with Python 3.10 or newer:

```sh
python -B -m unittest discover -s scripts -p "test_*.py" -v
python -B scripts/scaffold.py --target .
python -B scripts/tasker.py list
```

Inspect actual pass, failure, and skip results.
Use isolated fictional fixtures; preserve real runs and sources.
Keep technical tests separate from genuine reviewer independence, intended-person validation, and owner approval.
Use GitHub Actions for commit-specific Windows and Ubuntu results.
Retain native Debian desktop validation as unperformed until actually exercised.
Exclude private historical reports and machine paths from this public package.

## Publish source only

Publish only PUBLIC_FILES.json entries.
Run scripts/check_public.py --strict-tree and scripts/package_release.py before publication.
Keep books, real requests, run decisions, outputs, archives, and used lessons local.
Review actual file contents; pattern checks cannot establish complete privacy.
Use Git commit history for earlier release changes.
