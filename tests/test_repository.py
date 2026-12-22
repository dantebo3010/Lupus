"""Offline checks for repository inputs and local links."""
import csv
import re
import unittest

from src.validate import ROOT


class RepositoryChecks(unittest.TestCase):
    def test_input_tables(self):
        for path in (ROOT / 'data').glob('*.csv'):
            with self.subTest(file=path.name), path.open(newline='') as stream:
                reader = csv.reader(stream)
                header = next(reader)
                self.assertEqual(len(header), len(set(header)))
                keys = set()
                for row in reader:
                    self.assertEqual(len(row), len(header), reader.line_num)
                    key = tuple(row[:2] if path.name in ('audit.csv', 'wolf_packs.csv') else row[:1])
                    self.assertTrue(all(key))
                    self.assertNotIn(key, keys)
                    keys.add(key)
                self.assertTrue(keys)

    def test_local_links(self):
        pages = [ROOT/'README.md', ROOT/'src/index.html']
        for directory in ('docs', 'data'):
            pages.extend((ROOT/directory).glob('*.md'))
        for page in pages:
            for target in re.findall(r'(?:\]\(|href=")([^")]+)', page.read_text()):
                if target.startswith(('https://', 'http://', '#')):
                    continue
                with self.subTest(page=page.name, target=target):
                    self.assertTrue((page.parent/target.split('#')[0]).is_file())
