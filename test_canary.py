import unittest
from canary import *
class Core(unittest.TestCase):
    def test_equivalent(self):
        x=run()['equivalent'];self.assertNotEqual(x['baseline_raw_hash'],x['candidate_raw_hash'])
        self.assertFalse(x['vrp_set_changed']);self.assertEqual(x['changed_pairs'],0)
    def test_off_snapshot(self):
        x=run()['off_snapshot'];self.assertTrue(x['vrp_set_changed']);self.assertEqual(x['changed_pairs'],0)
    def test_transitions(self):
        x=run()['balanced'];self.assertEqual(x['matrix'],[[2,1,1],[1,2,1],[1,1,2]])
        self.assertEqual(x['changed_pairs'],6)
    def test_evidence(self):
        x=run()['unmatched_context'];self.assertEqual(x['decision'],'Indeterminate');self.assertFalse(x['rows'])
    def test_overlap_any_match(self):
        r=('192.0.2.0/25',64496)
        self.assertEqual(classify(r,normal([('192.0.2.0/24',25,64496),('192.0.2.0/25',25,64497)]))[0],V)
    def test_too_specific(self):
        self.assertEqual(classify(('192.0.2.0/25',64496),normal([('192.0.2.0/24',24,64496)]))[0],I)
    def test_as_zero(self):
        self.assertEqual(classify(('192.0.2.0/25',64496),normal([('192.0.2.0/24',25,0)]))[0],I)
    def test_missing(self):
        r,a,b=fixture();self.assertEqual(compare(r,a,[],True)['decision'],'Indeterminate')
    def test_bad_length(self):
        r,a,b=fixture();self.assertEqual(compare(r,a,[('2001:db8::/32',129,64496)],True)['decision'],'Indeterminate')
    def test_ipv6_maxlength(self):
        self.assertEqual(classify(('2001:db8::/64',64496),normal([('2001:db8::/32',64,64496)]))[0],V)
    def test_afi(self):
        self.assertEqual(classify(('192.0.2.0/24',64496),normal([('2001:db8::/32',64,64496)]))[0],N)
    def test_deduplicate(self):
        r,a,b=fixture();self.assertEqual(compare(r+r,a,b,True),compare(r,a,b,True))
if __name__=='__main__':unittest.main()
