"""Check public sources and the Git index for private data and secrets."""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

ROOT=Path(__file__).resolve().parents[1]
RUNTIME={'runs','cache','archives','data','delivery','.runtime','demo-output','dist','build','verification','.control','work','.git','.venv','__pycache__','RELEASE-MANIFEST.json'}
PATTERNS=[
    ('private run identifier',re.compile(r'run-\d{8}-[0-9a-f]{12}')),
    ('absolute Windows home path',re.compile(r'(?i)[a-z]:[\\/]Users[\\/][^\\/\s]+')),
    ('absolute Unix home path',re.compile(r'/(?:home|Users)/[^/\s]+')),
    ('GitHub credential',re.compile(r'gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{30,}')),
    ('API key shape',re.compile(r'\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}')),
    ('private key',re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')),
]
REDACTIONS={'scripts/test_controls.py':('fake = "run-'+'20261209-'+'0'*12+'"','fake = "fictional missing run"')}

def require(condition,message):
    if not condition:raise ValueError(message)

def unsafe_path(name):
    rel=PurePosixPath(name)
    return any((rel.is_absolute(),'..' in rel.parts,'\\' in name,':' in name))

def private_path(name):
    parts=PurePosixPath(name).parts
    return (not parts or parts[0] in RUNTIME or '__pycache__' in parts or
            (parts[0]=='stages' and 'output' in parts) or
            any(p.startswith('.env') for p in parts) or name.endswith(('.pyc','.tmp','.lock','.zip','.pdf')))

def public_path(root,name):
    rel=PurePosixPath(name)
    require(not (unsafe_path(name) or private_path(name)),
            'Not a public source path: '+name)
    root=Path(root).resolve();path=root.joinpath(*rel.parts)
    cursor=path
    while cursor!=root:
        require(not (cursor.is_symlink() or (hasattr(cursor,'is_junction') and cursor.is_junction())),
                'Linked public path refused: '+name)
        cursor=cursor.parent
    require(path.resolve().is_relative_to(root),'Public path escapes the source tree: '+name)
    return path

def public_files(root):
    data=json.loads((Path(root)/'PUBLIC_FILES.json').read_text(encoding='utf-8'))
    names=data['files']
    if not isinstance(names,list) or len(names)!=len(set(names)) or 'PUBLIC_FILES.json' not in names:
        raise ValueError('Public allowlist must contain unique paths and itself')
    for name in names:public_path(root,name)
    return names

def inventory_findings(root,names,strict_tree):
    names=set(names)
    findings=[]
    if (root/'.git').exists():
        result=subprocess.run(
            ['git','-C',str(root),'ls-files','-z'],
            capture_output=True,text=True,encoding='utf-8',
        )
        require(not result.returncode,'Cannot inspect the Git index')
        for name in filter(None,result.stdout.split('\0')):
            if private_path(name) or name not in names:
                findings.append({
                    'path':name,
                    'reason':'Git index contains a file outside the public allowlist',
                })
    if strict_tree:
        for path in root.rglob('*'):
            rel=path.relative_to(root)
            if all((set(rel.parts).isdisjoint(RUNTIME),path.is_file(),
                    rel.as_posix() not in names,not private_path(rel.as_posix()))):
                findings.append({
                    'path':rel.as_posix(),
                    'reason':'unlisted source-tree file',
                })
    return findings

def scan(root,strict_tree=False):
    root=Path(root).resolve();names=public_files(root);findings=[];contents={}
    for name in names:
        path=public_path(root,name)
        if not path.is_file():findings.append({'path':name,'reason':'missing public file'});continue
        try:text=path.read_text(encoding='utf-8')
        except UnicodeError:findings.append({'path':name,'reason':'unreviewed binary file'});continue
        contents[name]=text
        screened=text.replace(*REDACTIONS.get(name,('','')))
        hits=filter(lambda item:item[1].search(screened),PATTERNS)
        findings.extend({'path':name,'reason':label} for label,_ in hits)
    expected_decisions='# Workspace decisions\n\nNo decisions recorded. Follow TASKER.md for scoped decision records.\n'
    if contents.get('DECISIONS.md')!=expected_decisions:
        findings.append({'path':'DECISIONS.md','reason':'public source needs the empty decision template'})
    try:
        if json.loads(contents.get('learning/lessons.json',''))!={'format':1,'lessons':[],'history':[]}:
            findings.append({'path':'learning/lessons.json','reason':'used learning registry is private runtime data'})
    except (OSError,ValueError):
        findings.append({'path':'learning/lessons.json','reason':'missing or invalid empty registry'})
    findings.extend(inventory_findings(root,names,strict_tree))
    return {'ok':not findings,'public_files':len(names),'findings':findings,
            'scope':'Allowlisted files and Git index; optional clean-tree check. Pattern checks do not replace human review.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('--strict-tree',action='store_true')
    args=parser.parse_args()
    try:result=scan(args.root,args.strict_tree)
    except (ValueError,OSError,KeyError) as error:
        result={'ok':False,'error':str(error)}
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result['ok'] else 1)
