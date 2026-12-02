"""Regression tests for spec 1-slideFocus_error_cms (T1). Run: python3 -m unittest discover -s tests"""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = '5cabbf1'  # T1_plan.md base: slideFocus.ts blob cached by Sveltia without text
FOCUS = 'assets/slideFocus.ts'


def git(*args: str) -> str:
    return subprocess.run(['git', *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def code_lines(text: str) -> list[str]:
    """Non-comment, non-blank lines (comment = /** ... */ block or // line)."""
    text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    return [l for l in text.split('\n') if l.strip() and not l.strip().startswith('//')]


class TestSpec1SlideFocus(unittest.TestCase):
    def test_AC2_entries_unchanged(self):
        old = git('show', f'{BASE}:{FOCUS}')
        new = (ROOT / FOCUS).read_text(encoding='utf-8')
        self.assertEqual(code_lines(old), code_lines(new), 'map entries/code must be byte-identical')
        self.assertIn('export default slideFocus', new)
        # Sveltia reuses its cache while the sha is equal; the fix must change the blob sha.
        self.assertNotEqual(git('rev-parse', f'{BASE}:{FOCUS}').strip(),
                            git('hash-object', FOCUS).strip(), 'slideFocus.ts blob sha must change')

    def test_AC4_readme_note(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('could not be read', readme)
        self.assertIn('/admin', readme)

    def test_AC5_apply_names_slidefocus(self):
        with tempfile.TemporaryDirectory() as tmp:
            assets = Path(tmp) / 'assets'
            (assets / 'start').mkdir(parents=True)
            shutil.copy(ROOT / FOCUS, assets / 'slideFocus.ts')
            shutil.copy(ROOT / 'assets/altText.ts', assets / 'altText.ts')
            (assets / 'start' / 'IMG_1.jpg').write_bytes(b'x')
            (assets / 'start' / 'name.md').write_text(
                'IMG_1.jpg | 99-test-slajd.webp | Testowy slajd | 30% 50%\n', encoding='utf-8')
            before = (assets / 'slideFocus.ts').read_text(encoding='utf-8')
            r = subprocess.run([sys.executable, '-I', str(ROOT / 'scripts/apply_names.py'), str(assets)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            after = (assets / 'slideFocus.ts').read_text(encoding='utf-8')
            self.assertIn("    '99-test-slajd.webp': '30% 50%',", after)
            for line in before.split('\n'):
                if line.startswith("    '"):
                    self.assertIn(line, after.split('\n'), 'existing entries must survive')
            comment = re.match(r'/\*.*?\*/', before, re.S).group(0)
            self.assertTrue(after.startswith(comment), 'doc comment must stay intact')


if __name__ == '__main__':
    unittest.main()
