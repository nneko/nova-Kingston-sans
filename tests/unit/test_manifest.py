import unittest,csv,collections
class Inventory(unittest.TestCase):
 def test_exact(self):
  with open('tests/manifest.csv') as f:rows=list(csv.DictReader(f))
  self.assertEqual({r['Status'] for r in rows},{'ACCEPTED'})
  ids=[r['Unicode'] for r in rows];groups=collections.Counter(r['Batch'] for r in rows)
  self.assertEqual(len(ids),46491);self.assertEqual(len(set(ids)),46491)
  self.assertEqual(len(groups),99);self.assertLessEqual(max(groups.values()),750)
 def test_review(self):
  with open('tests/fixtures/selection.csv') as f:r=list(csv.DictReader(f))
  self.assertEqual(len(r),24);self.assertEqual(len(set(x['Unicode'] for x in r)),24)
if __name__=='__main__':unittest.main()
