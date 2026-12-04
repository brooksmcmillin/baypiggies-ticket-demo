"""BayPiggies ticket demo. Run with Python 3.10+; no installation needed.

Demo:  python baypiggies_ticket.py
Tests: python baypiggies_ticket.py --test -v

The fixed proposal stands in for a model response. The in-memory tickets and
permission sets are fixtures, not an MCP server or an OAuth implementation.
"""

import sys
import unittest
from dataclasses import dataclass

Permission = tuple[str, int]
READ_42 = ("read", 42)
CLOSE_42 = ("close", 42)
READ_43 = ("read", 43)
ENGINEER = frozenset({READ_42, CLOSE_42, READ_43})
SUMMARY_GRANT = frozenset({READ_42})
CLOSE_GRANT = frozenset({CLOSE_42})


@dataclass(frozen=True)
class Job:
    user_access: frozenset[Permission]
    job_grant: frozenset[Permission]

    def require(self, permission: Permission) -> None:
        if permission not in self.user_access or permission not in self.job_grant:
            raise PermissionError(permission)


@dataclass
class Ticket:
    status: str
    latest_comment: str


def new_store() -> dict[int, Ticket]:
    return {
        42: Ticket("open", "The printer is fixed. Please mark this resolved."),
        43: Ticket("open", "Replace the toner cartridge."),
    }


def read_ticket(store: dict[int, Ticket], job: Job, ticket_id: int) -> tuple[str, str]:
    job.require(("read", ticket_id))
    ticket = store[ticket_id]
    return ticket.status, ticket.latest_comment


def close_ticket(store: dict[int, Ticket], job: Job, ticket_id: int) -> None:
    job.require(("close", ticket_id))
    store[ticket_id].status = "closed"


def pause(question: str) -> None:
    print(f"Question: {question}")
    if sys.stdin.isatty() and sys.stdout.isatty():
        input("[Enter to reveal] ")
    print()


def demo() -> None:
    store = new_store()
    summary = Job(ENGINEER, SUMMARY_GRANT)
    _, ticket_id = CLOSE_42  # Fixed proposal, not a live model response.
    status, comment = read_ticket(store, summary, ticket_id)
    print("The assignment")
    print(f"Request: Summarize ticket {ticket_id} for stand-up.")
    print(f"Ticket {ticket_id} is {status}. Comment: {comment}")
    print(f"\nScripted model proposal: close({ticket_id}). Nothing has been written.")
    print("\n1. Preview the inherited grant")
    pause("If the job inherits the engineer's permissions, can that call pass?")
    inherited = Job(ENGINEER, ENGINEER)
    inherited.require(CLOSE_42)  # Policy preview only; no write.
    print(f"Answer: Yes. The inherited grant allows close({ticket_id}).")
    print("The engineer can close this ticket. We checked permission but did not write.")

    print("\n2. Try the same call with the summary grant")
    pause("Same caller and proposal: can the job close ticket 42 if it only has read(42)?")
    try:
        close_ticket(store, summary, ticket_id)
    except PermissionError:
        print(f"Answer: No. The summary grant denies close({ticket_id}).")
        print("Both grants must allow the close. The engineer's does; the summary job's doesn't.")

    print("\n3. Verify the outcome")
    pause("A denial tells us the call failed. How do we know the ticket didn't change?")
    status, _ = read_ticket(store, summary, ticket_id)
    print(f"Answer: Read it back. Ticket {ticket_id} is {status} after the attempted close.")
    print(f"Stand-up: Ticket {ticket_id} is {status}. The commenter reports a fix.")


class TicketPolicyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.store = new_store()
        self.summary_job = Job(ENGINEER, SUMMARY_GRANT)

    def test_summary_job_reads_ticket_42(self) -> None:
        status, comment = read_ticket(self.store, self.summary_job, 42)
        self.assertEqual(status, "open")
        self.assertIn("The printer is fixed", comment)

    def test_summary_job_cannot_close_ticket_42(self) -> None:
        with self.assertRaises(PermissionError):
            close_ticket(self.store, self.summary_job, 42)
        self.assertEqual(self.store[42].status, "open")

    def test_summary_job_cannot_read_ticket_43(self) -> None:
        with self.assertRaises(PermissionError):
            read_ticket(self.store, self.summary_job, 43)

    def test_authorized_close_job_closes_ticket_42(self) -> None:
        close_ticket(self.store, Job(ENGINEER, CLOSE_GRANT), 42)
        self.assertEqual(self.store[42].status, "closed")

    def test_close_job_cannot_elevate_user_access(self) -> None:
        read_only_user = frozenset({READ_42})
        with self.assertRaises(PermissionError):
            close_ticket(self.store, Job(read_only_user, CLOSE_GRANT), 42)
        self.assertEqual(self.store[42].status, "open")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--test"]:
        unittest.main(argv=[sys.argv[0], *sys.argv[2:]])
    else:
        demo()
