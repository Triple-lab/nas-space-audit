import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / 'nas-space-audit' / 'scripts' / 'scan.py'

class ScanTest(unittest.TestCase):
    def test_duplicates_and_empty_files(self):
        spec = importlib.util.spec_from_file_location('scan', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'a.txt').write_text('same', encoding='utf-8')
            (root / 'b.txt').write_text('same', encoding='utf-8')
            (root / 'c.txt').write_text('different', encoding='utf-8')
            (root / 'empty').touch()
            result = module.scan(root)
            self.assertEqual(result['file_count'], 4)
            self.assertEqual(result['duplicate_bytes'], 4)
            self.assertEqual(len(result['duplicate_groups']), 1)
            self.assertEqual(result['empty_files'], ['empty'])

if __name__ == '__main__':
    unittest.main()
