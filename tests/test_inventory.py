import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / 'scripts' / 'scan.py'
spec = importlib.util.spec_from_file_location('nas_scan', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class InventoryTest(unittest.TestCase):
    def test_extension_totals_and_case_normalization(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'one.TXT').write_bytes(b'ab')
            (root / 'two.txt').write_bytes(b'abc')
            (root / 'no-extension').write_bytes(b'x')
            result = module.scan(root)
            self.assertEqual(result['extensions']['.txt'], {'count': 2, 'size_bytes': 5})
            self.assertEqual(result['extensions']['(无扩展名)'], {'count': 1, 'size_bytes': 1})
            self.assertIn('.txt', module.report(result))

    def test_html_escapes_file_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'name & details.txt').write_bytes(b'x')
            html = module.report(module.scan(root))
            self.assertIn('name &amp; details.txt', html)


if __name__ == '__main__':
    unittest.main()
