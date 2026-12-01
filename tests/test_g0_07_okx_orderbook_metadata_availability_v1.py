import importlib.util
import pathlib
import unittest

P = pathlib.Path(__file__).resolve().parents[1] / "research" / "g0_07_okx_orderbook_metadata_availability_v1.py"
spec = importlib.util.spec_from_file_location("okxmeta", P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class MetadataProbeTests(unittest.TestCase):
    def test_utc_day_bounds(self):
        b,e=m.utc_day_bounds("2025-11-01")
        self.assertEqual(int(e)-int(b),86_399_999)
    def test_extract_nested_file_metadata(self):
        payload={"code":"0","data":[{"instFamily":"BTC-USDT","groupDetails":[
            {"filename":"BTC-USDT-SWAP-L2orderbook-2025-11-01.tar.gz","sizeMB":123.4,"url":"https://example.invalid/file"}
        ]}]}
        out=m.extract_file_metadata(payload)
        self.assertEqual(len(out),1)
        self.assertEqual(out[0]["filename"],"BTC-USDT-SWAP-L2orderbook-2025-11-01.tar.gz")
        self.assertEqual(out[0]["sizemb"],123.4)
        self.assertNotIn("url",out[0])
    def test_duplicate_metadata_deduplicated(self):
        x={"data":[{"filename":"x.tar.gz","size":"1"},{"filename":"x.tar.gz","size":"1"}]}
        self.assertEqual(len(m.extract_file_metadata(x)),1)
    def test_empty_payload(self):
        self.assertEqual(m.extract_file_metadata({"code":"0","data":[]}),[])
    def test_module5_dates_start_at_documented_cutoff(self):
        self.assertEqual(m.DATES_MODULE5[0],"2025-11-01")
        self.assertNotIn("2025-10-20",m.DATES_MODULE5)

if __name__ == "__main__": unittest.main()
