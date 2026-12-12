"""Requirements-specific/legacy boundaries in disposable copies only."""
import json,sys,unittest
sys.dont_write_bytecode=True
import test_quality as fixtures
import tasker

class Upgrade(unittest.TestCase):
    def setUp(self):
        self.q=fixtures.Quality('runTest');self.q.setUp();self.addCleanup(self.q.doCleanups)
        self.folder=self.q.folder;self.root=self.q.root;self.run=self.q.id
    def legacy(self):
        state=tasker.read_json(self.folder/'state.json');state.pop('quality_protocol',None)
        state.update(stage='complete',authoritative_output='REQUIREMENTS.md',review_complete=True,owner_approved=True)
        tasker.atomic_json(self.folder/'state.json',state)
        (self.folder/'review/quality-access.json').unlink()
        self.q.write('review/access.json',{'reviewers':[{'role':'historical','observation_saved':True,'old_custom_fields':{'retained':True}}]})
        self.q.write('REQUIREMENTS.md','Historical requirements R-OLD-001 and acceptance AC-OLD-001.\n')
        return (self.folder/'review/access.json').read_bytes()
    def test_legacy_resume_readonly_and_not_false_endorsement(self):
        self.legacy();before=tasker.inventory(self.root)
        answer=self.q.cli('resume','--id',self.run)
        self.assertEqual(before,tasker.inventory(self.root))
        self.assertEqual(answer['state']['authoritative_output'],'REQUIREMENTS.md')
        self.assertTrue(answer['state']['owner_approved'])
        self.assertFalse(answer['current_claims']['owner_approved'])
        self.assertEqual(answer['current_review']['protocol'],'legacy')
    def test_legacy_progress_without_new_claim_preserves_ledger(self):
        raw=self.legacy()
        self.q.cli('checkpoint','--id',self.run,'--stage','complete','--next','Owner review of historical handoff')
        self.assertEqual((self.folder/'review/access.json').read_bytes(),raw)
        self.assertTrue(self.q.cli('resume','--id',self.run)['state']['owner_approved'])
    def test_legacy_cannot_invent_new_current_assurance(self):
        raw=self.legacy()
        self.q.cli('checkpoint','--id',self.run,'--stage','complete','--next','Handoff','--review-complete','--evidence','review/access.json',code=2)
        self.assertEqual((self.folder/'review/access.json').read_bytes(),raw)
    def test_explicit_quality_optin_preserves_original_ledger(self):
        raw=self.legacy();old_state=(self.folder/'state.json').read_bytes();self.q.prepare()
        self.assertEqual((self.folder/'review/access.json').read_bytes(),raw)
        self.assertEqual((self.folder/'review/quality-legacy-state.json').read_bytes(),old_state)
        self.assertTrue((self.folder/'review/quality-access.json').exists())
        self.q.cli('checkpoint','--id',self.run,'--stage','complete','--output','REQUIREMENTS.md','--next','New handoff',code=2)
    def test_new_run_requires_quality_closure(self):
        self.assertEqual(tasker.read_json(self.folder/'state.json')['quality_protocol'],2)
        self.q.write('REQUIREMENTS.md','Nonempty but unreviewed requirements')
        self.q.cli('checkpoint','--id',self.run,'--stage','complete','--output','REQUIREMENTS.md',
                   '--review-complete','--evidence','REQUIREMENTS.md','--next','Handoff',code=2)
    def test_canonical_requirements_ready_not_product_implementation(self):
        fixtures.seed_reviews(self.q,self.run)
        status=self.q.cli('review','--id',self.run,'--action','status')
        self.assertTrue(status['ready_for_solution_selection'])
        self.assertNotIn('ready_for_implementation',status)
        self.assertFalse(status['product_implemented'])
        self.q.write('SOLUTION.md','Out-of-stage architecture')
        self.q.cli('checkpoint','--id',self.run,'--stage','complete','--output','SOLUTION.md',
                   '--review-complete','--evidence','review/quality-access.json','--next','Handoff',code=2)
    def test_even_accepted_memory_cannot_rewrite_source_or_requirements(self):
        fixtures.seed_reviews(self.q,self.run)
        names=['REQUEST.md','DRAFT.md','REQUIREMENTS.md','TRACEABILITY.md']
        before={n:(self.folder/n).read_bytes() for n in names}
        item=self.q.candidate(action='Ask whether a threshold is actually required; keep unsourced rules as proposals',
                              scope={'stage':'requirements-review'})
        self.q.accept(item);self.q.match(stage='requirements-review')
        self.q.write('use.json',{'decision':'apply','affected_ids':'R-001','reason':'Use a question/check only; no new obligation'})
        self.q.cli('lessons','--id',self.run,'--action','use','--lesson',item['id'],'--facts','facts.json','--record','use.json')
        self.assertEqual(before,{n:(self.folder/n).read_bytes() for n in names})
    def test_legacy_archive_recovery_retains_old_review_bytes(self):
        raw=self.legacy()
        args=['start','--request','Next','--action','archive','--ids',self.run]
        result=self.q.cli(*args);done=self.q.cli(*args,'--confirm',result['confirmation_token'])
        name=done['archives'][self.run].split('/')[-1]
        recovered=self.q.cli('recover','--archive',name)['recovered_run']
        path=self.root/'runs'/recovered
        self.assertEqual((path/'review/access.json').read_bytes(),raw)
        self.assertFalse((path/'review/quality-access.json').exists())
        self.assertEqual(self.q.cli('resume','--id',recovered)['current_review']['protocol'],'legacy')

    def test_explicit_reopen_cannot_revive_prior_review_assertion(self):
        fixtures.seed_reviews(self.q,self.run)
        self.q.cli('checkpoint','--id',self.run,'--stage','complete','--output','REQUIREMENTS.md',
                   '--review-complete','--evidence','review/quality-access.json','--next','Handoff')
        self.q.cli('checkpoint','--id',self.run,'--stage','draft','--next','Revisit affected requirement')
        for _ in range(2):
            answer=self.q.cli('resume','--id',self.run)
            self.assertFalse(answer['state']['review_complete'])
            self.assertFalse(answer['current_claims']['review_complete'])
            self.assertFalse(answer['current_review']['review_complete'])
            self.q.cli('checkpoint','--id',self.run,'--stage','draft','--next','Continue affected work')

    def test_legacy_optin_does_not_reassert_historical_review_claim(self):
        self.legacy();fixtures.seed_reviews(self.q,self.run)
        answer=self.q.cli('resume','--id',self.run)
        self.assertTrue(answer['current_review']['review_complete'])
        self.assertFalse(answer['current_claims']['review_complete'])
        self.q.cli('checkpoint','--id',self.run,'--stage','complete','--output','REQUIREMENTS.md',
                   '--review-complete','--evidence','review/quality-access.json','--next','Current handoff')
        self.assertTrue(self.q.cli('resume','--id',self.run)['current_claims']['review_complete'])

    def test_original_reviewers_can_reclose_current_cycle(self):
        fixtures.seed_reviews(self.q,self.run)
        self.q.cli('checkpoint','--id',self.run,'--stage','complete','--output','REQUIREMENTS.md',
                   '--review-complete','--evidence','review/quality-access.json','--next','Handoff')
        self.q.cli('checkpoint','--id',self.run,'--stage','review','--next','Recheck affected obligations')
        for role in ('practitioner','outside'):
            self.q.cli('review','--id',self.run,'--action','close','--reviewer',role,'--record','review/'+role+'-close.json')
        self.assertTrue(self.q.cli('review','--id',self.run,'--action','status')['review_complete'])
        self.assertFalse(self.q.cli('resume','--id',self.run)['current_claims']['review_complete'])
        self.q.cli('checkpoint','--id',self.run,'--stage','complete','--output','REQUIREMENTS.md',
                   '--review-complete','--evidence','review/quality-access.json','--next','Current handoff')
        self.assertTrue(self.q.cli('resume','--id',self.run)['current_claims']['review_complete'])

    def test_uninventoried_input_cannot_be_laundered_into_initial_context(self):
        self.q.prepare()
        self.q.write('inputs/uninventoried.md','Copied draft or lesson is not an original source')
        data=tasker.read_json(self.folder/'registration.json')
        data.update(id='source-check',session='fixture-source-check',kind='outside',
                    context=['REQUEST.md','inputs/uninventoried.md'])
        self.q.write('source-registration.json',data)
        args=['review','--id',self.run,'--action','prepare','--record','source-registration.json']
        self.q.cli(*args,code=2)
        sources=tasker.read_json(self.folder/'sources.json')
        sources.append({'managed_path':'inputs/uninventoried.md','authority':'Synthetic owner amendment, fixture only'})
        tasker.atomic_json(self.folder/'sources.json',sources)
        self.q.cli(*args)

    def test_inventoried_directory_child_is_valid_initial_source(self):
        self.q.prepare();self.q.write('inputs/folder/original.md','Actual copied source fixture')
        sources=tasker.read_json(self.folder/'sources.json');sources.append({'managed_path':'inputs/folder','kind':'directory'})
        tasker.atomic_json(self.folder/'sources.json',sources)
        data=tasker.read_json(self.folder/'registration.json')
        data.update(id='source-folder',session='fixture-source-folder',kind='outside',
                    context=['REQUEST.md','inputs/folder/original.md'])
        self.q.write('folder-registration.json',data)
        self.q.cli('review','--id',self.run,'--action','prepare','--record','folder-registration.json')

if __name__=='__main__':unittest.main(verbosity=2)
