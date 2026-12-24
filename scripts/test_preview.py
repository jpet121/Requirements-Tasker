import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class Preview(unittest.TestCase):
    def test_preview(self):
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "fixture"
            def call(script, *args, ok=True):
                p = subprocess.run([sys.executable, "-B", str(script), *args], capture_output=True)
                self.assertEqual(p.returncode, 0 if ok else 2, p.stderr)
                return p.stdout.decode("utf8")
            call(source / "scripts/scaffold.py", "--target", str(root))
            call(root / "scripts/tasker.py", "start", "--request", "Keep for 3 days")
            folder, = (root / "runs").iterdir()
            path = folder / "brief.json"
            def check(rows, ok):
                path.write_text(json.dumps(dict(scope="Å", excluded="Backup", needs=rows, pending=[])),encoding="utf8")
                def snapshot():
                    return {p:p.read_bytes() for p in root.rglob("*") if p.is_file()}
                before = snapshot()
                out = call(root / "scripts/brief.py", "--id", folder.name, ok=ok)
                self.assertEqual(before, snapshot())
                return out
            row = ["R1","REQUEST.md","3 days","Keep","record","read","found"]
            self.assertIn("AC-R1", check([row], True))
            check([row,row], False)
            check([], False)
            for i,value in [(1,"../REQUEST.md"),(2,"4 days"),(3," "), (5, "two\nlines")]:
                bad = row.copy()
                bad[i] = value
                check([bad],False)
