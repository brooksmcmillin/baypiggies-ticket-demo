# Your AI Agent Has Credentials. Now What?

An offline Python demo for BayPiggies. The engineer asks for a summary of ticket 42. A scripted model proposes closing it instead. Compare two grants, then read the ticket again to see what actually changed.

From the repository root, with Python 3.10 or newer:

```sh
python3 baypiggies_ticket.py
python3 baypiggies_ticket.py --test -v
```

No packages, network access, or credentials are needed to run the demo. In a terminal, press Enter at each question to reveal the next step. Redirect output to get the full transcript without pauses.

[Before-and-after code examples](baypiggies-before-and-after.md) show where to assign a job grant, where to enforce it, and how to keep a stale approval from closing an updated ticket.
