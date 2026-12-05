import unittest

from paper_observation_storage_guard import assess_storage, assess_process_health, build_alert_payload


class StorageGuardTests(unittest.TestCase):
    def test_storage_normal_low_and_hard_boundaries(self):
        self.assertEqual(assess_storage(101, 1000, 100, 20)["status"], "OK")
        self.assertEqual(assess_storage(100, 1000, 100, 20)["status"], "LOW_SPACE")
        self.assertFalse(assess_storage(100, 1000, 100, 20)["safe_stop"])
        self.assertTrue(assess_storage(20, 1000, 100, 20)["safe_stop"])
        self.assertTrue(assess_storage(19, 1000, 100, 20)["safe_stop"])

    def test_invalid_storage_fails_closed(self):
        for args in [(None, 1000, 100, 20), (-1, 1000, 100, 20),
                     (1001, 1000, 100, 20), (10, 1000, 10, 20)]:
            result = assess_storage(*args)
            self.assertEqual(result["status"], "INVALID")
            self.assertTrue(result["safe_stop"])

    def test_process_and_feed_health(self):
        self.assertFalse(assess_process_health(True, 5, 10)["safe_stop"])
        self.assertTrue(assess_process_health(False, 0, 10)["safe_stop"])
        self.assertTrue(assess_process_health(True, 11, 10)["safe_stop"])
        self.assertTrue(assess_process_health(True, -1, 10)["safe_stop"])

    def test_alert_payload_combines_guards_without_sending(self):
        storage = assess_storage(10, 1000, 100, 20)
        process = assess_process_health(True, 1, 10)
        alert = build_alert_payload(storage, process)
        self.assertTrue(alert["safe_stop"])
        self.assertEqual(alert["storage_status"], "HARD_LIMIT")
        self.assertEqual(alert["process_status"], "OK")


if __name__ == "__main__":
    unittest.main()
