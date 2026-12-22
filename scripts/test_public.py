"""Public distribution boundaries, using only isolated fictional data."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile
sys.dont_write_bytecode=True
from scaffold import install
from check_public import scan,public_files
from package_release import build_release,verify_archive
ROOT=Path(__file__).resolve().parents[1]

class PublicPackage(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='requirements-public-')
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name);self.root=self.base/'source'
        install(ROOT,self.root)
        # Release checks need the complete source checkout, including CI files.
        for name in public_files(ROOT):
            target = self.root / name
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
    def test_source_zip_exact_allowlist_and_empty_defaults(self):
        (self.root/'runs/private.txt').write_text('Fictional working data that must not ship',encoding='utf-8')
        result=build_release(self.root,self.base/'release')
        self.assertTrue(verify_archive(result['zip'])['ok'])
        with ZipFile(result['zip']) as z:
            names={n.removeprefix('Requirements-Tasker/') for n in z.namelist()}
            self.assertEqual(names,set(public_files(self.root))|{'RELEASE-MANIFEST.json'})
            self.assertFalse(any(n.startswith(('runs/','archives/','.control/','build/','verification/')) for n in names))
            self.assertEqual(json.loads(z.read('Requirements-Tasker/learning/lessons.json'))['lessons'],[])
    def test_used_decision_log_or_lesson_registry_refuses_publication(self):
        self.assertTrue(scan(self.root,True)['ok'])
        (self.root/'DECISIONS.md').write_text('Fictional private decision history',encoding='utf-8')
        self.assertFalse(scan(self.root,True)['ok'])
        with self.assertRaises(ValueError):build_release(self.root,self.base/'unsafe')
        shutil.copyfile(ROOT/'DECISIONS.md',self.root/'DECISIONS.md')
        (self.root/'learning/lessons.json').write_text(json.dumps({'format':1,'lessons':[{'id':'fictional'}],'history':[]}),encoding='utf-8')
        self.assertFalse(scan(self.root,True)['ok'])
    def test_allowlist_cannot_include_runtime_data(self):
        manifest=json.loads((self.root/'PUBLIC_FILES.json').read_text())
        manifest['files'].append('runs/private.txt')
        (self.root/'PUBLIC_FILES.json').write_text(json.dumps(manifest),encoding='utf-8')
        with self.assertRaises(ValueError):public_files(self.root)
    def test_archive_extra_member_invalidates_verification(self):
        result=build_release(self.root,self.base/'release')
        with ZipFile(result['zip'],'a') as z:z.writestr('Requirements-Tasker/extra.txt','Fictional extra')
        with self.assertRaises(ValueError):verify_archive(result['zip'])
    def test_checkout_bootstrap_adds_missing_runtime_directories(self):
        # A Git/source checkout has files only, no empty runtime directories.
        checkout=self.base/'checkout';checkout.mkdir()
        for name in public_files(ROOT):
            dst=checkout/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,dst)
        for args in [['scripts/scaffold.py','--target','.'],['scripts/tasker.py','list']]:
            p=subprocess.run([sys.executable,'-B',*args],cwd=checkout,capture_output=True,text=True,encoding='utf-8')
            self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        self.assertEqual(json.loads(p.stdout)['active_runs'],[])

if __name__=='__main__':unittest.main(verbosity=2)
