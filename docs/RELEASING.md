# Clean source releases
Use a new clean checkout. Keep local work elsewhere. Review PUBLIC_FILES.json,
run the tests and `python -B scripts/check_public.py --strict-tree`, then run
`python -B scripts/package_release.py --output <new-output-folder>`.
The output is a versioned source ZIP, release manifest and SHA256SUMS.txt.
Verify with `python -B scripts/package_release.py --verify <zip>` and inspect
the extracted package. An existing ZIP is never overwritten. Keep public tags
and assets immutable; create a new version for subsequent documentation/code.
Do not package private runtime folders or substitute a ZIP of a used workspace.
