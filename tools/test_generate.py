#!/usr/bin/env python3
"""Tests of the patch names that generate.py assigns.

    python3 tools/test_generate.py
"""
import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402


def commit(subject, sha="a" * 40):
    return {"sha": sha, "subject": subject, "key": generate.subject_key(subject)}


def record(subject, state="series", sha="b" * 40):
    return {"sha": sha, "state": state, "subject": subject}


def assign(commits, names, same=()):
    missing = generate.assign_names(commits, names, lambda name, c: (name, c["subject"]) in same)
    return [c["patch"] for c in commits], missing


class Names(unittest.TestCase):
    def test_first_names(self):
        got, missing = assign([commit("[bugs #1] a"), commit("[bugs #2] b"), commit("[bugs #2] c"),
                               commit("[local #0007] d")], {})
        self.assertEqual(got, ["bugs-1.patch", "bugs-2-1.patch", "bugs-2-2.patch",
                               "local-0007.patch"])
        self.assertEqual(missing, [])

    def test_second_commit_stays_when_the_first_left(self):
        names = {"bugs-2-1.patch": record("[bugs #2] b", "r17307"),
                 "bugs-2-2.patch": record("[bugs #2] c")}
        got, missing = assign([commit("[bugs #2] c")], names)
        self.assertEqual(got, ["bugs-2-2.patch"])
        self.assertEqual(missing, [])
        self.assertEqual(names["bugs-2-1.patch"], record("[bugs #2] b", "r17307"))

    def test_new_commit_does_not_take_a_name_that_left(self):
        names = {"bugs-1.patch": record("[bugs #1] fix and test", "r17307")}
        got, _ = assign([commit("[bugs #1] test")], names)
        self.assertEqual(got, ["bugs-1-2.patch"])
        self.assertEqual(names["bugs-1.patch"]["state"], "r17307")

    def test_second_commit_does_not_rename_the_first(self):
        names = {"bugs-1.patch": record("[bugs #1] a")}
        got, _ = assign([commit("[bugs #1] a"), commit("[bugs #1] b")], names)
        self.assertEqual(got, ["bugs-1.patch", "bugs-1-2.patch"])

    def test_numbers_are_not_used_twice(self):
        names = {"bugs-2-1.patch": record("[bugs #2] b"),
                 "bugs-2-3.patch": record("[bugs #2] d", "withdrawn")}
        got, _ = assign([commit("[bugs #2] b"), commit("[bugs #2] e")], names)
        self.assertEqual(got, ["bugs-2-1.patch", "bugs-2-4.patch"])

    def test_missing_commit_is_reported_and_keeps_its_line(self):
        names = {"bugs-1.patch": record("[bugs #1] a"), "bugs-3.patch": record("[bugs #3] x")}
        got, missing = assign([commit("[bugs #3] x")], names)
        self.assertEqual(missing, ["bugs-1.patch"])
        self.assertEqual(names["bugs-1.patch"], record("[bugs #1] a"))

    def test_new_subject_with_the_recorded_diff_keeps_the_name(self):
        names = {"bugs-1.patch": record("[bugs #1] old subject")}
        got, missing = assign([commit("[bugs #1] new subject")], names,
                              same={("bugs-1.patch", "[bugs #1] new subject")})
        self.assertEqual(got, ["bugs-1.patch"])
        self.assertEqual(missing, [])
        self.assertEqual(names["bugs-1.patch"], record("[bugs #1] new subject", sha="a" * 40))

    def test_hash_and_state_are_recorded(self):
        names = {}
        assign([commit("[feature-requests #1038] f", sha="c" * 40)], names)
        self.assertEqual(names, {"feature-requests-1038.patch":
                                 record("[feature-requests #1038] f", sha="c" * 40)})


if __name__ == "__main__":
    unittest.main()
