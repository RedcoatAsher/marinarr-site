import unittest

from refresh import clean, merge


class MergeTest(unittest.TestCase):
    def test_failed_fetch_keeps_last_entry(self):
        old = {"a": {"h": "a", "v": "old"}, "b": {"h": "b", "v": "old"}}
        fetched = {"a": {"h": "a", "v": "new"}}
        entries, ok = merge([("a", ""), ("b", ""), ("c", "")], old, lambda h, k: fetched.get(h))
        self.assertEqual(entries, [{"h": "a", "v": "new"}, {"h": "b", "v": "old"}])
        self.assertEqual(ok, 1)

    def test_clean_strips_emoji_and_entities(self):
        self.assertEqual(clean("cozy winter music ❄️ lofi &amp; beats"), "cozy winter music lofi & beats")


if __name__ == "__main__":
    unittest.main()
