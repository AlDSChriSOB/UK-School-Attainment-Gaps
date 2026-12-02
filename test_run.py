import unittest
from run import BASE,analyse,read_csv
class SchoolTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.data=list(read_csv((BASE/'source.csv').read_bytes()))
    def test_baseline(self):
        n,d=analyse(self.data)
        self.assertEqual(n['gap'],15.5)
        self.assertEqual((len(d),sum(r['status']=='Included' for r in d)),(299,297))
        self.assertEqual(n['release_status'],'Final')
    def test_suppression(self):
        _,d=analyse(self.data)
        for r in d:
            if r['status']!='Included':
                self.assertIsNone(r['gap']);self.assertIsNone(r['disadvantaged_n'])
            else:self.assertGreaterEqual(min(r['disadvantaged_n'],r['comparison_n']),50)
        self.assertEqual(sum(r['status']=='Included' for r in analyse(self.data,100)[1]),292)
    def test_duplicates(self):
        with self.assertRaises(ValueError):analyse(self.data+[self.data[0]])
    def test_invalid_average(self):
        d=[dict(r) for r in self.data];d[0]['average']='91'
        with self.assertRaises(ValueError):analyse(d)
