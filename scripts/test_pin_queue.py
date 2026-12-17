import unittest,datetime,json
from unittest.mock import patch
from urllib.error import HTTPError
from build_guides import ROOT
from plan_pins import schedule
from check_store import probe

class QueueTests(unittest.TestCase):
    def test_next_available(self):
        pins=json.loads((ROOT/'data/pins.json').read_text())
        candidate=next(p for p in reversed(pins) if 'shop/' in p['link'])
        rest=[p for p in pins if p!=candidate]
        start=datetime.date.fromisoformat(rest[0]['date'])
        after=schedule(rest[:],[candidate],start)
        self.assertNotIn(after[-1]['date'],{p['date'] for p in rest})
        self.assertEqual(after[:-1],rest)
        with self.assertRaises(ValueError):
            schedule(pins,[candidate],start)

    def test_unavailable(self):
        for code,word in [(404,'Missing'),(403,'Unverified'),(429,'Unverified')]:
            with patch('urllib.request.urlopen',side_effect=HTTPError('url',code,'',{},None)):
                self.assertIn(word,probe('https://www.etsy.com/listing/123/example'))

if __name__=='__main__':
    unittest.main()
