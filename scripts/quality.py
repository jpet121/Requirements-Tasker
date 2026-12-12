"""Content-bound review, bounded debugging and scoped, advisory lessons.

These controls check recorded evidence and ordering, not the truth of an AI claim.
Semantic review and execution provenance must come from the actual operator.
"""
from pathlib import Path, PurePosixPath
import json
import re
import unicodedata
import tasker as t

FINAL = ('REQUIREMENTS.md', 'TRACEABILITY.md', 'review/FINDINGS.md', 'review/COVERAGE.md')
SLUG = re.compile(r'[a-z][a-z0-9-]{0,59}\Z')
IDENTITY_VERSION = 2
METHOD_FILES = ('AGENTS.md','DECISIONS.md','START_HERE.md','TASKER.md','stages/01-draft.md','stages/02-review-repair.md',
                'docs/DEBUG-LEARNING.md','docs/RECORDS.md',
                'scripts/tasker.py','scripts/quality.py')


def require(condition, message):
    if not condition:
        raise t.SafetyError(message)


def text(value):
    require(isinstance(value, str) and bool(value.strip()), 'A nonempty text value is required')
    return value.strip()


def normalized(value):
    result=' '.join(re.findall(r'\w+', unicodedata.normalize('NFKC', text(value)).casefold()))
    require(result, 'Normalized text must contain a word or number')
    return result


def identity(value):
    """Exact identity: preserve operators, punctuation, case and internal spacing."""
    return unicodedata.normalize('NFC',text(value))


def ref(folder, name, source=False):
    require(isinstance(name,str) and name.strip(), 'A run-relative evidence/file path is required')
    name = t.managed_relative(folder, name, text_required=not source)
    raw = (folder/name).read_bytes()
    require((folder/name).stat().st_nlink == 1, 'Hard-linked evidence refused')
    return {'path': name, 'sha256': t.digest(raw)}


def refs(folder, names, source=False):
    return [ref(folder, n, source=source) for n in names]


def check_ref(folder, record):
    return ref(folder, record['path'],source=True) == record


def read_record(folder, name):
    ref(folder, name)
    value = t.read_json(folder/name)
    require(isinstance(value, dict), 'Record must be a JSON object')
    return value


def source_files(root, folder):
    names = ['REQUEST.md', 'sources.json']
    for source in t.read_json(folder/'sources.json'):
        path = source['managed_path']
        require(PurePosixPath(path).parts[0] in ('REQUEST.md', 'inputs'), 'Unexpected managed input')
        target = folder/path
        if target.is_dir():
            names.extend(path+'/'+n for n in t.inventory(target)['files'])
        else:
            names.append(path)
    result = {r['path']:r['sha256'] for r in refs(folder, sorted(set(names)),source=True)}
    return result


def validation_files(root,folder):
    result={'DECISIONS.md':ref(folder,'DECISIONS.md',source=True)['sha256']}
    for name in METHOD_FILES:
        t.safe_component((root/name).parent); t.safe_component(root/name)
        result['@root/'+name] = t.digest((root/name).read_bytes())
    return result


def frozen(root, folder, names):
    return {'sources':source_files(root, folder),
            'artifacts':{r['path']:r['sha256'] for r in refs(folder, names)},
            'validation':validation_files(root,folder)}


def release_current(root,folder,entry):
    release=entry['release']
    return (release['sources']==source_files(root,folder)
            and release['artifacts']==frozen(root,folder,('DRAFT.md',))['artifacts']
            and check_ref(folder,entry['released_traceability']))


def registered_integrity(root,folder,entry):
    return (entry['source_baseline']==source_files(root,folder)
            and check_ref(folder,entry['isolation_evidence'])
            and entry['context_inventory']==t.inventory(folder/'review/contexts'/entry['id'])
            and check_ref(folder,entry['observation']) and release_current(root,folder,entry))


def classify_change(root,folder,entry,data):
    current=validation_files(root,folder)
    prior=entry.get('closure',{}).get('final',{}).get('validation',entry.get('initial_validation'))
    change=data.get('change_classification')
    if change is not None:
        require(isinstance(change,dict),'Change classification must be an object')
        require(change.get('kind')!='material_owner_change',
                'Material owner scope/requirement change: amend the governing REQUEST/input source and obtain a new independent source interpretation')
        require(change.get('kind')=='engineering_or_operating_change','Unknown change classification')
        text(change.get('reason'))
        require(isinstance(change.get('affected_ids'),list) and change['affected_ids'],'Name affected IDs for the recheck')
        require(change.get('validation_signature')==t.digest(t.canonical(current).encode('utf-8')),
                'Recheck classification must bind the current validation signature from review status')
    require(current==prior or change is not None,
            'Decisions/method changed: original reviewers may recheck with explicit change_classification; material owner changes need new source interpretation')
    return change


def review_db(folder):
    path=folder/'review/quality-access.json'
    value = t.read_json(path) if path.exists() else {'reviewers':[]}
    require(isinstance(value.get('reviewers'), list), 'Invalid reviewer ledger')
    return value


def reviewer(db, name):
    matches = [r for r in db['reviewers'] if r['id']==name]
    require(len(matches)==1, 'Unknown or duplicated reviewer ID')
    return matches[0]


def review(root, folder, args):
    db = review_db(folder)
    if args.action == 'status':
        return review_status(root, folder)
    if args.action == 'prepare':
        data = read_record(folder, args.record)
        name = text(data['id']); require(SLUG.fullmatch(name), 'Reviewer ID must be a safe slug')
        session = text(data['session'])
        require(all(r['id']!=name and r['session']!=session for r in db['reviewers']),
                'Reviewer ID/session already used; each reviewer needs its own context')
        require(session != text(data['author_session']), 'Draft author cannot be the fresh reviewer')
        require(data['kind'] in ('practitioner','outside','specialist'), 'Unknown review kind')
        require(isinstance(data['fresh_context_verified'], bool), 'Freshness must be explicit true or false')
        context = data['context']
        require(isinstance(context, list) and context and len(context)==len(set(context)), 'Distinct initial source paths required')
        require('REQUEST.md' in context, 'Initial review needs the original request')
        baseline = source_files(root,folder)
        for n in context:
            require(n in ('REQUEST.md','DECISIONS.md','sources.json') or n.startswith('inputs/'),
                    'Initial context may contain only original request, source copies and owner decisions')
            require(n in baseline or n=='DECISIONS.md',
                    'Initial context file is not in the declared source inventory; preserve/inventory an owner amendment before review')
        # Validate everything before creating a reviewer folder or ledger entry.
        initial = refs(folder, context,source=True)
        isolation = ref(folder, data['isolation_evidence'])
        baseline = source_files(root,folder)
        entry = {'id':name,'session':session,'author_session':text(data['author_session']),
                 'kind':data['kind'],'perspective':text(data['perspective']), 'rationale':text(data['rationale']),
                 'modeled':True,'fresh_context_verified':data['fresh_context_verified'],
                 'isolation_evidence':isolation,'initial_sources':initial,'source_baseline':baseline,
                 'initial_validation':validation_files(root,folder),
                 'registered_at':t.now()}
        context_root = folder/'review/contexts'/name
        require(not context_root.exists(), 'Initial context already exists; preserved')
        if not protocol_enabled(folder):
            snapshot=folder/'review/quality-legacy-state.json'
            t.safe_component(snapshot)
            if not snapshot.exists():
                with snapshot.open('xb') as out:out.write((folder/'state.json').read_bytes())
            entry['legacy_state_snapshot']=ref(folder,'review/quality-legacy-state.json',source=True)
        context_root.mkdir()
        for record in initial:
            destination = context_root/record['path']; destination.parent.mkdir(parents=True,exist_ok=True)
            with destination.open('xb') as out: out.write((folder/record['path']).read_bytes())
        t.atomic_json(context_root/'MANIFEST.json', {'files':initial, 'instruction':
            'Read only this context. Save independent observations before receiving draft, lessons, or other findings.'})
        entry['context_inventory'] = t.inventory(context_root)
        db['reviewers'].append(entry)
    else:
        entry = reviewer(db, args.reviewer)
        require(entry['source_baseline']==source_files(root,folder), 'Sources changed; register a new review context for affected revision')
        require(entry['context_inventory']==t.inventory(folder/'review/contexts'/entry['id']), 'Initial review context changed')
        if args.action == 'observe':
            require('observation' not in entry and 'release' not in entry, 'Initial observation already recorded; preserved')
            entry['observation'] = ref(folder,args.file)
            entry['observed_at'] = t.now()
        elif args.action == 'release':
            require('observation' in entry and check_ref(folder,entry['observation']), 'Save unchanged initial observations before draft release')
            require('release' not in entry, 'Draft already released; preserve the release record')
            trace=ref(folder,'TRACEABILITY.md')
            released=folder/'review/releases'; released.mkdir(exist_ok=True)
            trace_path=released/(entry['id']+'-TRACEABILITY.md')
            with trace_path.open('xb') as out:out.write((folder/trace['path']).read_bytes())
            entry['released_traceability']=ref(folder,trace_path.relative_to(folder).as_posix())
            entry['release'] = frozen(root,folder,('DRAFT.md',))
            entry['released_at'] = t.now()
        elif args.action == 'close':
            require('release' in entry and check_ref(folder,entry['observation']), 'Draft release/unchanged observation required')
            require(release_current(root,folder,entry),
                    'Released draft or saved original mapping changed; preserve original and review the actual revision')
            data = read_record(folder,args.record)
            require(data['session']==entry['session'], 'Closure must identify the registered reviewer session')
            require(data['disposition'] in ('ready','blocked','provisional'), 'Unknown design disposition')
            require(isinstance(data['open_ids'],list), 'Open IDs must be explicit')
            require(data['disposition']!='ready' or not data['open_ids'], 'Ready cannot carry unresolved mandatory IDs')
            require(data['disposition']!='ready' or entry['fresh_context_verified'], 'Unverified freshness cannot claim ready')
            classification=classify_change(root,folder,entry,data)
            closure = {'report':ref(folder,data['report']), 'disposition':data['disposition'],
                       'review_cycle':t.read_json(folder/'state.json').get('review_cycle',0),
                       'open_ids':data['open_ids'],'final':frozen(root,folder,FINAL),'at':t.now(),
                       'change_classification':classification}
            entry.setdefault('closure_history',[]).append(closure)
            entry['closure']=closure
    t.atomic_json(folder/'review/quality-access.json',db)
    return {'reviewer':entry['id'],'action':args.action,'record_saved':True}


def protocol_enabled(folder):
    return t.read_json(folder/'state.json').get('quality_protocol')==2 or (folder/'review/quality-access.json').exists()


def review_status(root, folder):
    if not protocol_enabled(folder):
        return {'protocol':'legacy','reviewers':[],'review_complete':False,
                'ready_for_solution_selection':False,'debug_blockers':debug_status(folder)['blockers'],
                'assurance':'Historical review retained; current mechanical quality evidence is unverified, not failed. Resume is read-only; new quality review is explicit opt-in.'}
    rows=[]
    current_sources=source_files(root,folder)
    for entry in review_db(folder)['reviewers']:
        valid=False; reason='Closure not recorded'
        try:
            valid=('closure' in entry and entry['closure'].get('review_cycle',0)==t.read_json(folder/'state.json').get('review_cycle',0)
                   and registered_integrity(root,folder,entry)
                   and check_ref(folder,entry['closure']['report'])
                   and entry['closure']['final']==frozen(root,folder,FINAL))
            reason='Content-bound closure current' if valid else 'Missing or changed source/review evidence'
        except (KeyError,OSError,ValueError,t.SafetyError):
            reason='Missing or changed source/review evidence'
        rows.append({'id':entry['id'],'session':entry['session'],'kind':entry['kind'],
                     'governing_revision':entry['source_baseline']==current_sources,
                     'fresh_context_verified':entry['fresh_context_verified'],'current':valid,'reason':reason,
                     'disposition':entry.get('closure',{}).get('disposition')})
    governing=[r for r in rows if r['governing_revision']]
    current=[r for r in governing if r['current']]
    complete={'practitioner','outside'} <= {r['kind'] for r in current}
    # Extra registered reviews also need disposition; their findings cannot vanish.
    complete=complete and len(current)==len(governing)
    blockers=debug_status(folder)['blockers']
    ready=complete and not blockers and all(r['fresh_context_verified'] and r['disposition']=='ready' for r in governing)
    return {'reviewers':rows,'review_complete':complete,'ready_for_solution_selection':ready,
            'validation_signature':t.digest(t.canonical(validation_files(root,folder)).encode('utf-8')),
            'debug_blockers':blockers,'product_implemented':False,
            'limit':'Content/order checks verify recorded artifacts, not truthful execution or OS-level isolation.'}


def validate_completion(root, folder):
    status=review_status(root,folder)
    require(status['review_complete'], 'Complete requires current practitioner and outside closure evidence; use review status')
    refs(folder,FINAL)


def claim_status(root,folder,state):
    review_current=review_status(root,folder)['review_complete']
    result={'review_complete':False,'user_validated':False,'owner_approved':False}
    try:binding=frozen(root,folder,FINAL)
    except (OSError,KeyError,ValueError,t.SafetyError):return result
    for key in ('review_complete','user_validated','owner_approved'):
        if not state.get(key):continue
        if key=='review_complete' and not review_current:continue
        for entry in reversed(state.get('claim_evidence',[])):
            if entry.get(key):
                try:result[key]=(entry.get('review_cycle',0)==state.get('review_cycle',0)
                                 and entry.get('binding')==binding and check_ref(folder,entry['artifact']))
                except (OSError,KeyError,ValueError,t.SafetyError):result[key]=False
                break
    return result


def debug_db(folder):
    path=folder/'debug.json'
    return t.read_json(path) if path.exists() else {'format':1,'issues':[]}


def debug_status(folder):
    rows=[]
    for issue in debug_db(folder)['issues']:
        try:current=all(check_ref(folder,r) for r in issue['evidence']+issue.get('continuation_evidence',[]))
        except (OSError,ValueError,t.SafetyError):current=False
        rows.append({'id':issue['id'],'status':issue['status'],'evidence_current':current,
                     'affected_ids':issue['affected_ids'],'rounds':issue['rounds']})
    blockers=[r for r in rows if next(i for i in debug_db(folder)['issues'] if i['id']==r['id'])['severity']=='blocker'
              and (r['status']!='resolved' or not r['evidence_current'])]
    return {'issues':rows,'blockers':blockers,'instruction':'Only affected IDs are blocked; continue independent authorized work.'}


def debug(root, folder, args):
    if args.action=='status': return debug_status(folder)
    data=read_record(folder,args.record)
    require(re.fullmatch(r'DBG-\d{3,}',text(data['id'])), 'Use stable DBG-001 style IDs')
    require(data['status'] in ('investigating','resolved','backlog'), 'Unknown debug status')
    require(data['severity'] in ('blocker','advisory'), 'Unknown debug severity')
    require(isinstance(data['affected_ids'],list) and data['affected_ids'], 'Affected IDs required')
    require(data['severity']!='blocker' or data['status']!='backlog', 'Mandatory blockers cannot be hidden in backlog')
    for key in ('expected','observed','cause','next_action'):text(data[key])
    evidence=refs(folder,data['evidence'])
    require(evidence,'Observed issue needs evidence')
    if data['status']=='resolved':
        for key in ('correction','verification','valid_case','failure_case'):text(data[key])
        require(data.get('cause_confirmed') is True,'Resolution needs confirmed cause; otherwise retain hypothesis')
    db=debug_db(folder)
    previous=next((i for i in db['issues'] if i['id']==data['id']),None)
    history=previous.get('history',[])+[{k:v for k,v in previous.items() if k!='history'}] if previous else []
    rounds=(previous['rounds'] if previous else 0)+(data['status']=='investigating')
    distinction=[]
    if previous and data['status']=='investigating':
        continuation=data.get('continuation',{})
        require(continuation.get('kind') in ('new_evidence','failed_check','material_assumption'), 'A concrete continuation trigger is required')
        text(continuation.get('detail'))
        seen={r['sha256'] for old in history for r in old['evidence']+old.get('continuation_evidence',[])}
        novel={r['sha256'] for r in evidence}-seen
        if continuation['kind']=='new_evidence':
            require(novel,'No new evidence content: copying, renaming, reordering or replaying proof does not justify another round')
        else:
            distinction=refs(folder,continuation.get('distinction',[]))
            require(novel or {r['sha256'] for r in distinction}-seen,
                    'Changed check/material assumption needs a concrete new distinguishing record; unchanged supporting evidence may remain')
    budget=previous.get('round_budget',3) if previous else 3
    extensions=list(previous.get('extension_decisions',[])) if previous else []
    if rounds>budget:
        decision=args.extend_decision
        require(decision and decision in (folder/'DECISIONS.md').read_text(encoding='utf-8'),
                'Investigation budget reached; record an explicit owner extension decision or leave affected scope pending')
        require(decision not in extensions,'This extension decision was already consumed; a new actual owner extension is required')
        extensions.append(decision)
        budget+=1
    item={**data,'evidence':evidence,'rounds':rounds,'round_budget':budget,
          'continuation_evidence':distinction,'extension_decisions':extensions,'at':t.now(),'history':history}
    db['issues']=[i for i in db['issues'] if i['id']!=data['id']]+[item]
    t.atomic_json(folder/'debug.json',db)
    return {'issue':data['id'],'status':data['status'],'rounds':rounds,'remaining_rounds':budget-rounds,
            'lesson_promotion_required':False}


def lesson_db(root):
    path=root/'learning/lessons.json'; t.safe_component(path.parent); t.safe_component(path)
    db=t.read_json(path)
    require(db.get('format')==1 and isinstance(db.get('lessons'),list), 'Invalid lesson registry')
    ids=[i['id'] for i in db['lessons']]
    require(len(ids)==len(set(ids)), 'Duplicate lesson IDs; reconcile registry')
    for item in db['lessons']:
        require(item['status'] in ('candidate','accepted','superseded','retired'), 'Unknown lesson status')
    return db


def scope(value):
    require(isinstance(value,dict) and value, 'Explicit nonempty applicability facts required; no universal default')
    result={identity(k):identity(v) for k,v in value.items()}
    require(len(result)==len(value),'Applicability keys collide after normalization')
    return result


def lesson_signature(item):
    value={k:item[k] for k in ('family','trigger','action','scope','exclude','limits','evidence')}
    value.update(identity_version=item.get('identity_version',0),author_sessions=item.get('author_sessions',[]))
    return t.digest(t.canonical(value).encode('utf-8'))


def context_current(root,record):
    try:
        require(t.ID.fullmatch(record['run']),'Invalid context run identity')
        path=record['path']; pure=PurePosixPath(path)
        require(len(pure.parts)==3 and pure.parts[:2]==('review','contexts') and SLUG.fullmatch(pure.parts[2]),
                'Invalid registered context path')
        folder=root/'runs'/record['run']
        if folder.exists():
            t.run_path(root,record['run'])
            return t.inventory(folder/path)==record['inventory']
        prefix=path+'/'
        for receipt in (root/'archives').glob('*.zip.json'):
            t.safe_component(receipt);value=t.read_json(receipt)
            require(value.get('location')=='archives/'+receipt.name[:-5],'Archive receipt path mismatch')
            if value.get('source_id')!=record['run']:continue
            whole=value['inventory']
            subset={'files':{n[len(prefix):]:v for n,v in whole['files'].items() if n.startswith(prefix)},
                    'dirs':[n[len(prefix):] for n in whole['dirs'] if n.startswith(prefix)]}
            if subset==record['inventory']:
                return t.verify_zip(root/value['location'],whole)==value['sha256']
        return False
    except (OSError,KeyError,ValueError,t.SafetyError):return False


def evidence_current(root, item):
    try:
        for record in item['evidence']:
            require(t.ID.fullmatch(record['run']), 'Invalid evidence run identity')
            folder=root/'runs'/record['run']
            if folder.exists():
                t.run_path(root,record['run'])
                require(check_ref(folder,{k:record[k] for k in ('path','sha256')}),'Evidence changed')
            else:
                found=False
                for receipt in (root/'archives').glob('*.zip.json'):
                    t.safe_component(receipt); value=t.read_json(receipt)
                    require(value.get('location')=='archives/'+receipt.name[:-5], 'Archive receipt path mismatch')
                    expected=value.get('inventory',{}).get('files',{}).get(record['path'],{})
                    if value.get('source_id')==record['run'] and expected.get('sha256')==record['sha256']:
                        require(t.verify_zip(root/value['location'],value['inventory'])==value['sha256'],'Archive changed')
                        found=True; break
                require(found,'Original evidence unavailable after deletion')
        return True
    except (OSError,KeyError,ValueError,t.SafetyError):return False


def active_lesson(root,item):
    return (item['status']=='accepted' and item.get('identity_version')==IDENTITY_VERSION
            and item.get('accepted_signature')==lesson_signature(item)
            and item.get('accepted_metadata_signature')==t.digest(t.canonical({
                'acceptance':item.get('acceptance'),'conflicts':item.get('conflicts')}).encode('utf-8'))
            and evidence_current(root,item) and evidence_current(root,{'evidence':item.get('acceptance',{}).get('evidence',[])})
            and bool(item.get('acceptance',{}).get('evidence'))
            and context_current(root,item.get('acceptance',{}).get('context',{})))


def similar(db,item):
    a=set(normalized(item['trigger']+' '+item['action']).split())
    result=[]
    for other in db['lessons']:
        if other['id']==item.get('id') or other['status'] in ('retired','superseded'):continue
        b=set(normalized(other['trigger']+' '+other['action']).split())
        if other['family']==item['family'] or len(a&b)/max(1,len(a|b))>=0.5:
            result.append(other['id'])
    return result


def lessons(root, folder, args):
    db=lesson_db(root)
    previous_items=json.loads(json.dumps(db['lessons']))
    if args.action=='list':
        return {'lessons':[{'id':i['id'],'family':i['family'],'status':i['status'],
                           'identity_version':i.get('identity_version',0),'contributors':i.get('author_sessions',[]),
                           'usable':active_lesson(root,i),'scope':i['scope'],
                           'signature':lesson_signature(i)} for i in db['lessons']]}
    if args.action=='match':
        facts=scope(read_record(folder,args.facts)); matched=[]; skipped=[]
        for item in db['lessons']:
            applicable=all(facts.get(k)==v for k,v in item['scope'].items())
            excluded=any(all(facts.get(k)==v for k,v in e.items()) for e in item['exclude'])
            if applicable and not excluded and active_lesson(root,item):
                matched.append({'id':item['id'],'trigger':item['trigger'],'action':item['action'],
                                'limits':item['limits'],'conflicts':item.get('conflicts',[])})
            elif applicable:skipped.append({'id':item['id'],'reason':'Excluded, unaccepted or stale evidence/review'})
        return {'suggestions':matched,'skipped':skipped,'authority':'Advisory; current requirements and owner decisions govern.',
                'semantic_limit':'Facts must be inventoried honestly; matching is conditional exact matching, not inferred applicability.'}
    data=read_record(folder,args.record)
    if args.action=='candidate':
        for key in ('family','trigger','action','limits'):text(data[key])
        item={k:identity(data[k]) for k in ('family','trigger','action','limits')}
        item['scope']=scope(data['scope'])
        require(isinstance(data['exclude'],list), 'Exclusions must be explicit')
        item['exclude']=[scope(x) for x in data['exclude']]
        item['evidence']=[{'run':args.id,**r} for r in refs(folder,data['evidence'])]
        require(item['evidence'],'Lesson needs actual evidence; a transcript anecdote alone is not a validated fix')
        item['author_session']=text(data['author_session']);item['author_sessions']=[item['author_session']]
        item['identity_version']=IDENTITY_VERSION
        key={k:item[k] for k in ('family','scope','exclude','limits')}
        key.update(trigger=identity(item['trigger']),action=identity(item['action']),identity_version=IDENTITY_VERSION)
        fingerprint=t.digest(t.canonical(key).encode('utf-8'))
        existing=next((i for i in db['lessons'] if i['fingerprint']==fingerprint and i['status'] not in ('retired','superseded')),None)
        if existing:
            combined=list({t.canonical(r):r for r in existing['evidence']+item['evidence']}.values())
            if combined!=existing['evidence']:
                existing['evidence']=combined; existing['status']='candidate'
                existing['author_sessions']=sorted(set(existing['author_sessions']+[item['author_session']]))
                existing.pop('accepted_signature',None)
            target=existing; duplicate=True
            unchanged=combined==next(i for i in previous_items if i['id']==existing['id'])['evidence']
        else:
            item.update(id='LSN-'+str(max([int(i['id'][4:]) for i in db['lessons']]+[0])+1).zfill(3),
                        fingerprint=fingerprint,status='candidate',created_at=t.now())
            db['lessons'].append(item); target=item; duplicate=False
        result={'id':target['id'],'exact_duplicate_merged':duplicate,'possible_related':similar(db,target),
                'status':target['status'],'signature':lesson_signature(target)}
        if duplicate and unchanged:
            return {**result,'registry_changed':False}
    else:
        matches=[i for i in db['lessons'] if i['id']==args.lesson]
        require(len(matches)==1,'Unknown lesson'); item=matches[0]
        if args.action=='accept':
            require(item['status']=='candidate','Only a candidate can be accepted')
            require(item.get('identity_version')==IDENTITY_VERSION and item.get('author_sessions'),
                    'Legacy lesson identity/contributor provenance is unverified; preserve history and create a reviewed candidate from original evidence')
            require(evidence_current(root,item),'Candidate evidence missing/changed')
            entry=reviewer(review_db(folder),data['reviewer'])
            require(entry['fresh_context_verified'] and 'release' in entry and registered_integrity(root,folder,entry),
                    'Fresh registered reviewer with saved observation and draft release required')
            require(entry['session'] not in item['author_sessions'],'Any lesson/evidence contributor cannot approve that canonical lesson')
            classification=classify_change(root,folder,entry,data)
            require(data['signature']==lesson_signature(item),'Lesson changed since review')
            report=ref(folder,data['report'])
            require(data.get('sanitized') is True,'Explicit sanitized-content review required; raw private evidence stays local')
            related=set(similar(db,item)); dispositions=data['related_dispositions']
            require(isinstance(dispositions,dict) and set(dispositions)==related,'Disposition required for every related/possible duplicate lesson')
            for value in dispositions.values():text(value)
            conflicts=data['conflicts']; require(isinstance(conflicts,list),'Conflicts must be explicit')
            for conflict in conflicts:
                require(conflict['id'] in {i['id'] for i in db['lessons']} and conflict['id']!=item['id'],'Unknown/self conflict')
                text(conflict['reason']); text(conflict['applicability_difference'])
            item.update(status='accepted',accepted_signature=lesson_signature(item),last_validated=t.now(),
                        acceptance={'reviewer_session':entry['session'],'report':{'run':args.id,**report},
                                    'evidence':[{'run':args.id,**r} for r in (report,entry['isolation_evidence'],entry['observation'],ref(folder,args.record),
                                                                          ref(folder,'DRAFT.md'),entry['released_traceability'])],
                                    'context':{'run':args.id,'path':'review/contexts/'+entry['id'],'inventory':entry['context_inventory']},
                                    'change_classification':classification,'related_dispositions':dispositions},conflicts=conflicts)
            item['accepted_metadata_signature']=t.digest(t.canonical({
                'acceptance':item['acceptance'],'conflicts':item['conflicts']}).encode('utf-8'))
        elif args.action in ('retire','supersede'):
            text(data['reason'])
            if args.action=='supersede':
                replacement=next((i for i in db['lessons'] if i['id']==data['replacement']),None)
                require(replacement and replacement['id']!=item['id'] and active_lesson(root,replacement),
                        'Replacement must be a distinct current accepted lesson')
                item['superseded_by']=replacement['id']
            item.update(status='retired' if args.action=='retire' else 'superseded',reason=data['reason'])
        elif args.action=='use':
            require(active_lesson(root,item),'Lesson is unaccepted or stale')
            facts=scope(read_record(folder,args.facts))
            require(all(facts.get(k)==v for k,v in item['scope'].items()),'Lesson does not match inventoried facts')
            text(data['reason']); text(data['affected_ids'])
            require(data['decision'] in ('apply','exception','reject'),'Choose apply, exception or reject')
            excluded=any(all(facts.get(k)==v for k,v in e.items()) for e in item['exclude'])
            require(not excluded or data['decision']!='apply','Excluded context cannot apply this lesson')
            local=folder/'learning.json'
            uses=t.read_json(local) if local.exists() else {'uses':[]}
            uses['uses'].append({**data,'id':item['id'],'signature':lesson_signature(item),'facts':facts,'at':t.now()})
            t.atomic_json(local,uses)
            return {'recorded':True,'shared_lesson_changed':False,'authority':'Run-local rationale; requirements remain authoritative.'}
        result={'id':item['id'],'status':item['status']}
    db['history'].append({'at':t.now(),'action':args.action,'run':args.id,**result,
                         'previous':next((i for i in previous_items if i['id']==result['id']),None)})
    t.atomic_json(root/'learning/lessons.json',db)
    return result


def add_parsers(commands):
    p=commands.add_parser('review',help='Record source-only contexts, observations, draft release and final closure')
    p.add_argument('--id',required=True); p.add_argument('--action',required=True,choices=['prepare','observe','release','close','status'])
    p.add_argument('--reviewer'); p.add_argument('--record'); p.add_argument('--file')
    p=commands.add_parser('debug',help='Record evidence and bounded investigation; no mandatory lesson promotion')
    p.add_argument('--id',required=True); p.add_argument('--action',required=True,choices=['record','status'])
    p.add_argument('--record'); p.add_argument('--extend-decision')
    p=commands.add_parser('lessons',help='Candidate, review, retrieve and apply scoped advisory lessons')
    p.add_argument('--id'); p.add_argument('--action',required=True,choices=['list','candidate','accept','match','use','retire','supersede'])
    p.add_argument('--record'); p.add_argument('--lesson'); p.add_argument('--facts')


def dispatch(root,args):
    readonly=(args.command=='lessons' and args.action in ('list','match')) or args.action=='status'
    if readonly:
        folder=t.run_path(root,args.id) if args.id else None
        require(folder is not None or args.action=='list','This action requires --id')
        return globals()[args.command](root,folder,args)
    with t.writer(root):
        require(args.id,'This action requires --id')
        folder=t.run_path(root,args.id)
        require(args.record or (args.command=='review' and args.action in ('observe','release')),'This action needs --record run-relative.json')
        return globals()[args.command](root,folder,args)
