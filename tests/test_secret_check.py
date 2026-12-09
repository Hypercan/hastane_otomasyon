import importlib.util
import subprocess
import shutil
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('check_secrets', Path(__file__).resolve().parents[1] / 'scripts/check_secrets.py')
scanner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scanner)


@unittest.skipUnless(shutil.which('git'), 'Git tarayıcı testi host veya CI ortamında çalıştırılır')
class SecretScanTests(unittest.TestCase):
    def test_detects_present_and_deleted_keys_without_returning_the_key(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            def git(*args):
                return subprocess.check_output(['git', *args], cwd=root, stderr=subprocess.DEVNULL)
            git('init')
            fake = 'sk-' + 'demoFakeKeyForScannerOnly' * 3
            (root / 'example.txt').write_text(fake)
            git('add', '.')
            self.assertEqual(scanner.scan(root), ['example.txt'])
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-m', 'fixture')
            (root / 'example.txt').write_text('Temiz içerik')
            git('add', '.')
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-m', 'remove fixture')
            self.assertEqual(scanner.scan(root), [])
            result = scanner.scan(root, history=True)
            self.assertEqual(result, ['history:example.txt'])
            self.assertNotIn(fake, str(result))
