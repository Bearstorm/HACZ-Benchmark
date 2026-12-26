import pathlib
import tempfile
import struct
import unittest
from fixture import generate, checksum

class FixtureTest(unittest.TestCase):
    def test_pcap(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"test.pcap"
            self.assertEqual(generate(p,10,512),(10,5540))
            data=p.read_bytes()
            self.assertEqual(len(data),24+10*(16+554))
            self.assertEqual(data[:4],bytes.fromhex("d4c3b2a1"))
            self.assertEqual(checksum(data[54:74]),0)
    def test_bounds(self):
        with self.assertRaises(ValueError):
            generate("/unused",1000001)

if __name__=="__main__":
    unittest.main()
