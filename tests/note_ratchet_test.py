"""Synthetic notes only. Run with python tests/note_ratchet_test.py."""
import unittest
from note_ratchet import check_notes


class NoteTests(unittest.TestCase):
    header = b"book\tverse\tn\twords\tnote\n"
    first = b"Book\t2:1\t8\t1\treads differently here\n"
    second = b"Book\t2:1\t8\t1\treports a different wording here\n"
    fixed = b"Book\t2:1\t8\t1\tspecific explanation\n"

    def check(self, old, new, expected):
        failures = []
        check_notes(self.header + old, self.header + new, failures.append)
        self.assertEqual(len(failures), expected, failures)

    def test_identity(self):
        for row in (self.first, self.second):
            self.check(row, self.fixed, 0)
            self.check(self.first, row, 0)
            self.check(self.fixed, row, 1)
            self.check(row, row + row, 1)
            for before, after in [(b"Book", b"Other"), (b"2:1", b"2:2"),
                                  (b"\t8\t", b"\t9\t"), (b"\t1\t", b"\t2\t")]:
                self.check(row, row.replace(before, after), 1)

    def test_missing(self):
        self.check(b"", self.first, 1)
        self.check(self.first, b"", 1)


if __name__ == "__main__":
    unittest.main()
