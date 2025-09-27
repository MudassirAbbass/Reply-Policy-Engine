import unittest, tempfile, json
from pathlib import Path
import main as m


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = m.connect(':memory:')
        self.addCleanup(self.db.close)
        self.policy = json.loads(Path('policy.json').read_text())
        self.req = dict(language='en', tone='friendly', topic='refund')

    def test_precheck_before_generator(self):
        result = m.process(self.db, self.policy, {}, lambda r:self.fail())
        self.assertEqual(result['status'], 'blocked')

    def test_approval(self):
        r = m.process(self.db, self.policy, self.req, lambda r:'We will review.')
        self.assertEqual(r['status'], 'pending')
        m.decide(self.db, r['id'], 'approved', 'A')
        with self.assertRaises(ValueError):
            m.decide(self.db, r['id'], 'approved', 'A')

    def test_wording(self):
        self.assertTrue(m.postcheck('GUARANTEED!', 'en', self.policy))
        self.assertTrue(m.postcheck('Hello', 'ur', self.policy))


    def test_template(self):
        result=m.process(self.db,self.policy,self.req,m.draft)
        self.assertEqual(result['status'],'pending')
        self.assertIn('refund',self.db.execute('SELECT body FROM drafts').fetchone()[0])
