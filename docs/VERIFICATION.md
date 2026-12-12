# Verification and limits

The source uses Python 3.10+ standard-library controls, no third-party runtime
packages. The original repaired build passed 86 isolated tests on Windows Python
3.14.5; a fresh no-history senior reviewer independently ran the same full suite,
63 adversarial checks and 6 legacy-state checks. Its findings repaired review-claim
resurrection after reopening and admission of undeclared files to fresh contexts.
These are historical development observations, not certification of every future
agent. Private raw records and personal paths are not distributed.

The public source has additional privacy/package regression tests. Run:
```sh
python -B -m unittest discover -s scripts -p "test_*.py" -v
python -B scripts/scaffold.py --target .
python -B scripts/tasker.py list
python -B scripts/check_public.py --strict-tree
python -B scripts/package_release.py
```
Platform-specific fixtures may be skipped where unavailable; inspect actual logs.
Current Windows/Ubuntu matrix results belong to the exact commit in GitHub Actions.
An Ubuntu CLI check is not a native Debian/XFCE desktop validation. The public
edition uses a representable dead PID in each OS's lock fixture.

Tests cover preservation, Unicode/BOM/binary sources, managed path/link refusal,
locks, archive corruption, interrupted cleanup, changed/new work preservation,
recovery, separate claims, historical legacy records, review cycles, source-only
admission, contributor/context integrity, case/operators, duplicate conflicts,
stale evidence, local exceptions and investigation budgets. Fixtures use explicitly
synthetic sessions; they are not real interviews or agent independence evidence.

Hashes bind bytes. They do not prove actual owner identity, truthful tool execution,
complete source interpretation, semantic applicability or good requirements. Fresh
reviewer creation must actually happen. No OS-level read sandbox or tamper-proof
signed ledger is claimed. No new business project/product is executed by these tests.
