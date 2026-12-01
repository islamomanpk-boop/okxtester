import importlib.util
import io
import pathlib
import unittest

P=pathlib.Path(__file__).resolve().parents[1]/"research"/"g0_07_okx_orderbook_sample_inspection_v1.py"
spec=importlib.util.spec_from_file_location("orderbooksample",P)
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class SampleInspectionTests(unittest.TestCase):
    def test_utc_bounds(self):
        b,e=m.utc_bounds("2026-11-19")
        self.assertEqual(int(e)-int(b),86_399_999)
    def test_csv_rows_and_action_counts(self):
        data=b"ts,action,side,px,sz,orders\n100,snapshot,bids,10,2,1\n100,snapshot,asks,11,3,1\n200,update,bids,10,1,2\n"
        r=m.inspect_csv_stream(io.BytesIO(data),"book.csv")
        self.assertEqual(r["rows"],3)
        self.assertEqual(r["action_counts"],{"snapshot":2,"update":1})
        self.assertEqual(r["side_counts"],{"bids":2,"asks":1})
        self.assertEqual(r["consecutive_timestamp_groups"],2)
    def test_matching_file_name_contract(self):
        expected=f"{m.FAMILY}-SWAP-L2orderbook-5000lv-{m.DAY}"
        self.assertIn("AVAX-USDT-SWAP-L2orderbook-5000lv-2026-11-19",expected)

if __name__=="__main__": unittest.main()
