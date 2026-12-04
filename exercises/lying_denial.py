"""Catch the lying denial: intentionally incorrect, in-memory exercise only.

Run: python3 exercises/lying_denial.py -v
"""

import unittest


def close_ticket(store: dict[int, str], grant: set[tuple[str, int]], ticket: int) -> None:
    store[ticket] = "closed"
    if ("close", ticket) not in grant:
        raise PermissionError(f"Cannot close ticket {ticket}")


class CloseTests(unittest.TestCase):
    def test_summary_job_denied(self) -> None:
        store = {42: "open"}
        with self.assertRaises(PermissionError):
            close_ticket(store, {("read", 42)}, 42)
        # Your turn: after the exception, what must still be true about store[42]?

    def test_close_job_succeeds(self) -> None:
        store = {42: "open"}
        close_ticket(store, {("close", 42)}, 42)
        self.assertEqual(store[42], "closed")


if __name__ == "__main__":
    unittest.main()
