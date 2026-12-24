import itertools
import unittest
from protocol import *
from experiment import run

class ProtocolTests(unittest.TestCase):
    def test_oracle_finite_domain(self):
        for a,b in itertools.product(VALUES, repeat=2):
            self.assertEqual(oracle(a,b),a+b)

    def test_exhaustive_handshake(self):
        self.assertEqual(handshake(Peer(),Transcript()),(True,25))

    def test_faulty_peer(self):
        for bug in ["off_by_one","rare","max"]:
            self.assertFalse(handshake(Peer(bug),Transcript())[0])

    def test_changed_meaning_rejected(self):
        altered=dict(CONTRACT,meaning="maximum of two integers")
        self.assertFalse(handshake(Peer(),Transcript(),altered)[0])

    def test_stale_epoch_rejected(self):
        self.assertFalse(handshake(Peer(epoch=2),Transcript(),expected_epoch=1)[0])

    def test_unknown_message_rejected(self):
        for msg,active in [([1,1,2,1,2],False),([2,1,2,1,2],True),
                           ([1,9,2,1,2],True),([1,1,2,1,3],True),
                           ([1,1,2,True,1],True),([True,1,2,1,1],True)]:
            with self.assertRaises(ValueError): Peer().dispatch(msg,active)

    def test_replay_rejected(self):
        p=Peer()
        p.dispatch([1,1,7,1,1],True)
        with self.assertRaises(ValueError): p.dispatch([1,1,7,1,1],True)

    def test_wrong_response_binding(self):
        with self.assertRaises(ValueError): decode([1,2,8,0],7,True)
        with self.assertRaises(ValueError): decode([True,2,7,0],7,True)
        with self.assertRaises(ValueError): decode(canonical_response(8,0),7,False)

    def test_small_workload_skips_negotiation(self):
        result=run(8,"certified")
        self.assertEqual(result["certification_attempts"],0)
        self.assertEqual(result["correct_accepted"],8)

    def test_large_workload_admits(self):
        result=run(1024,"certified")
        self.assertEqual(result["certification_attempts"],1)
        self.assertEqual(result["correct_accepted"],1024)
        self.assertLess(result["payload_bytes"],run(1024,"canonical")["payload_bytes"])

    def test_unannounced_drift_per_call(self):
        result=run(256,"certified",audit=1,drift=101,bug="max")
        self.assertEqual(result["wrong_accepted"],0)
        self.assertGreater(result["abstained"],0)
        self.assertEqual(result["revocations"],1)

    def test_sparse_audit_limit(self):
        r=run(256,"certified",audit=32,drift=101,bug="max")
        self.assertGreater(r["wrong_accepted"],0)
        self.assertEqual(r["revocations"],1)

    def test_announced_epoch_recertifies(self):
        r=run(256,"certified",audit=32,drift=101,bug="max",epoch_change=True)
        self.assertEqual(r["wrong_accepted"],0)
        self.assertEqual(r["certification_attempts"],2)

if __name__=="__main__": unittest.main()
