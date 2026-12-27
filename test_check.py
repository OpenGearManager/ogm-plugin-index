# SPDX-License-Identifier: MIT
"""python3 -m unittest"""

import copy
import json
import unittest

from check import check

LAMP = {
    "id": "lamp",
    "name": "Lamp",
    "description": "Desk lamps",
    "repository": "https://github.com/somebody/ogm-plugin-lamp",
    "platforms": ["linux-x86_64"],
    "usb_ids": ["1234:00ff", "abcd"],
    "categories": ["light"],
}


def index(*entries):
    return json.dumps({"format": 1, "plugins": list(entries)})


class Check(unittest.TestCase):
    def test_good(self):
        fan = LAMP | {"id": "fan", "repository": "https://github.com/a/fan.x", "usb_ids": []}
        self.assertEqual(check(index(fan, LAMP)), [])
        self.assertEqual(check(index()), [])

    def test_bad_fields(self):
        bad = {
            "id": ["", "Lamp", "../x", "a" * 65, "actions", "lamp\n", 1],
            "name": ["", "a" * 81, "a\nb", "a\u202eb", " a", None],
            "description": ["", "a" * 401, "a\tb"],
            "repository": [
                "http://github.com/a/b",
                "https://github.com/a",
                "https://github.com/a/b/",
                "https://github.com/a/b.git",
                "https://github.com/a/..",
                "https://github.com/a/b?c",
                "https://github.com/a/b\n",
                "https://github.com.example.org/a/b",
                "https://me@github.com/a/b",
                "https://gitlab.com/a/b",
            ],
            "platforms": [[], ["linux"], ["linux-x86_64", "linux-x86_64"], "linux-x86_64", [1]],
            "usb_ids": [["1234:"], ["12345"], ["ABCD"], ["1234:00ff:1"], [4660], ["0"] * 1001],
            "categories": [[], ["nonsense"], None],
        }
        for field, values in bad.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    self.assertTrue(check(index(LAMP | {field: value})))
            entry = copy.copy(LAMP)
            del entry[field]
            with self.subTest(missing=field):
                self.assertTrue(check(index(entry)))
        self.assertTrue(check(index(LAMP | {"new": 1})))
        self.assertTrue(check(index("lamp")))

    def test_bad_lists(self):
        other = LAMP | {"id": "zoo"}
        self.assertIn("twice", " ".join(check(index(LAMP, LAMP))))
        self.assertIn("twice", " ".join(check(index(LAMP, other))))
        fan = LAMP | {"id": "fan", "repository": "https://github.com/a/fan"}
        self.assertIn("order", " ".join(check(index(LAMP, fan))))

    def test_bad_files(self):
        for text in (
            "",
            "[]",
            '{"format": 1}',
            '{"format": 2, "plugins": []}',
            '{"format": true, "plugins": []}',
            '{"format": 1, "plugins": {}}',
            '{"format": 1, "plugins": [], "plugins": []}',
        ):
            with self.subTest(text=text):
                self.assertTrue(check(text))


if __name__ == "__main__":
    unittest.main()
