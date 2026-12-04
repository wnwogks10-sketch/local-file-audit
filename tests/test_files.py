from pathlib import Path
import tempfile
import unittest
from audit_files import audit
from read_utf8 import read_utf8

class Tests(unittest.TestCase):
    def test_content_not_filename(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/'a.txt').write_bytes(b'abc'); (p/'b.txt').write_bytes(b'abc')
            (p/'c.txt').write_bytes(b'xyz')
            r=audit(p)
            self.assertEqual(r['duplicates'][0]['paths'], ['a.txt','b.txt'])
            self.assertEqual(len(r['duplicates']),1)
            self.assertEqual(r['errors'],[])
            self.assertEqual((p/'a.txt').read_bytes(),b'abc')
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(audit(d)['files'],[])
    def test_bom_and_crlf(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x'; p.write_bytes(b'\xef\xbb\xbfhello\r\n')
            self.assertEqual(read_utf8(p),b'hello\r\n')
            self.assertTrue(p.read_bytes().startswith(b'\xef\xbb\xbf'))
    def test_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x';p.write_bytes(b'\xff')
            with self.assertRaises(UnicodeError):read_utf8(p)
    def test_invalid_root(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x';p.write_text('x')
            with self.assertRaises(ValueError):audit(p)

if __name__ == '__main__':unittest.main()
