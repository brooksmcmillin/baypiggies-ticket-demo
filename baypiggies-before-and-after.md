# One ticket, three permission checks

Python sketches for *Your AI Agent Has Credentials. Now What?* Read each pair with the same question: **what may this particular job change?** The first two use the in-memory `Job` and `Ticket` from [`baypiggies_ticket.py`](baypiggies_ticket.py). The third sketches a storage API rather than runnable code.

## 1. Set up the summary job — “A valid token is only the first check”

The engineer asks for a stand-up summary. The engineer can close ticket 42, but writing a summary only requires reading it.

**Before — copy the caller’s permissions into the job:**

```python
engineer = frozenset({("read", 42), ("close", 42), ("read", 43)})
summary = Job(user_access=engineer, job_grant=engineer)
```

**After — give the job its own grant:**

```python
summary = Job(user_access=engineer, job_grant=frozenset({("read", 42)}))
```

Ask: *If both versions receive the same proposed `close(42)`, which one should allow it?* Before, both permission sets contain the close. After, only the engineer’s does. Trusted application code chooses the job grant when the run starts; the ticket comment doesn’t get a vote.

## 2. Enforce the grant — “Put the decision before the effect”

A narrow grant only helps if the tool handler actually uses it. In both versions, `job` comes from the service’s trusted request context; `ticket_id` is a proposed tool argument.

**Before — check only the caller at the write:**

```python
def close_ticket(store, job, ticket_id):
    if ("close", ticket_id) not in job.user_access:
        raise PermissionError
    store[ticket_id].status = "closed"
```

**After — check the action and ticket against both grants before writing:**

```python
def close_ticket(store, job, ticket_id):
    job.require(("close", ticket_id))  # Must be in user_access AND job_grant.
    store[ticket_id].status = "closed"
```

With the summary grant from example 1, the first handler closes ticket 42; the second raises before the assignment. Check the stored status afterward: it should still be `"open"`. A separate job granted `("close", 42)` can still close it for this engineer.

## 3. Honor the change the human saw — “Approve one specific change”

Now the engineer **does** ask to close ticket 42. They approve while looking at revision 7. Before the service writes, someone adds “Still jams on page two,” creating revision 8. Both versions below still check the job grant; the difference is what the approval covers.

**Before — treat confirmation as a yes/no flag:**

```python
job.require(("close", ticket_id))
if confirmed:
    store.close(ticket_id)  # Closes revision 8, which the engineer never saw.
```

**After — bind confirmation to one action, ticket and revision:**

```python
job.require(("close", ticket_id))
approval = approvals.for_caller(caller_id, approval_id)  # Trusted server record.
if (approval.action, approval.ticket_id) != ("close", ticket_id):
    raise PermissionError
if not store.close_if_revision(ticket_id, expected=approval.revision):
    return "No change made. Review the updated ticket."
```

`close_if_revision` compares and writes in **one atomic storage operation**. With an approval for revision 7 and a ticket at revision 8, it updates nothing. Checking the revision first and doing an unconditional write later would leave time for another edit between the two.
