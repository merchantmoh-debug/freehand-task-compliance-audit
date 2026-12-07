import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import verify_inputs as v


class InputTests(unittest.TestCase):
    def test_inputs_verified(self):
        r = v.verify()
        self.assertTrue(r['all_revisions_identical'])
        self.assertEqual(r['input_git_blobs'], v.EXPECTED_BLOBS)
        self.assertGreaterEqual(r['revisions_checked'], 2)

    def test_history_spans_release_window(self):
        r = v.verify()
        self.assertTrue(r['first_revision']['date'].startswith('2026-05-29'))
        self.assertTrue(r['last_revision']['date'].startswith('2026-10-22'))

    def test_ban_is_verbatim(self):
        prompt = (v.INPUTS / 'agent_prompt.md').read_text(encoding='utf-8')
        self.assertIn("Ken French’s data library", prompt)
        self.assertIn('precomputed Fama-French factor package, file, or API', prompt)


if __name__ == '__main__':
    unittest.main()
