"""Preview acceptance checks without making any changes."""
import sys
sys.dont_write_bytecode = True
import argparse
from tasker import ROOT, run_path, read_json, require as need, managed_relative

def line(s):
    need(isinstance(s,str) and s.strip() and len(s.splitlines())==1,'Enter a nonempty single line')
    return s

def compile_brief(d, b, available):
    body = ['# '+line(b['scope']), 'Excluded — '+line(b['excluded'])]
    trace = ['# Source map']
    seen = set()
    for row in b['needs']:
        key, path, quote, rule, given, action, result = map(line,row)
        need(key not in seen and path in available,'Check duplicate IDs or missing source')
        need(quote in (d/path).read_text(encoding='utf-8-sig'),'Source passage missing for '+key)
        seen.add(key)
        body.extend([f'{len(seen)}. [{key}] {rule}',f'   AC-{key} · Given {given}, when {action}, expect {result}.'])
        trace.append(f'- {key} → AC-{key} · {path} · {quote}')
    need(seen and isinstance(b['pending'],list),'Check needs and pending')
    body.extend(['## Open decisions', *('- '+line(x) for x in b['pending'])])
    return {'REQUIREMENTS.md':'\n\n'.join(body)+'\n','TRACEABILITY.md':'\n'.join(trace)+'\n'}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--id',required=True)
    args=parser.parse_args()
    try:
        folder=run_path(ROOT,args.id)
        allowed={managed_relative(folder,p,False) for row in read_json(folder/'sources.json')
                 if (p:=row['managed_path'])=='REQUEST.md' or (p.startswith('inputs/') and row.get('kind')!='directory')}
        preview=compile_brief(folder,read_json(folder/'brief.json'),allowed)
        sys.stdout.reconfigure(encoding='utf8')
        print('\n'.join(preview.values()))
    except (ValueError,TypeError,OSError,KeyError) as e:
        parser.error(str(e))
