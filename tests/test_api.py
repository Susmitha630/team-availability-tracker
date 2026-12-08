import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app  # noqa: E402


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "test.db")
        self.client = create_app(self.path).test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_list_has_5_to_8_members(self):
        data = self.client.get("/members").get_json()
        self.assertTrue(5 <= len(data) <= 8)
        self.assertEqual(set(data[0]), {"id", "name", "role", "available"})
        self.assertTrue(all(isinstance(m["available"], bool) for m in data))

    def test_patch_persists(self):
        first = self.client.get("/members").get_json()[0]
        wanted = not first["available"]
        res = self.client.patch(f"/members/{first['id']}", json={"available": wanted})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["available"], wanted)
        # a brand-new app instance (like a server restart) still sees the change
        again = create_app(self.path).test_client().get("/members").get_json()[0]
        self.assertEqual(again["available"], wanted)

    def test_unknown_member_404(self):
        res = self.client.patch("/members/9999", json={"available": True})
        self.assertEqual(res.status_code, 404)

    def test_bad_body_400(self):
        for body in ({}, {"available": "yes"}, {"available": 1}, [1]):
            res = self.client.patch("/members/1", json=body)
            self.assertEqual(res.status_code, 400, body)

    def test_seed_runs_only_once(self):
        n = len(self.client.get("/members").get_json())
        create_app(self.path)
        create_app(self.path)
        self.assertEqual(len(self.client.get("/members").get_json()), n)


if __name__ == "__main__":
    unittest.main()
