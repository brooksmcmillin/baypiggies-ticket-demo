# Your AI Agent Has Credentials. Now What?

[Presentation Slides
](https://slides.brooksmcmillin.com/baypiggies.html#1)

An offline Python demo for BayPiggies. The engineer asks for a summary of ticket 42. A scripted model proposes closing it instead. Compare two grants, then read the ticket again to see what actually changed.

From the repository root, with Python 3.10 or newer:

```sh
python3 baypiggies_ticket.py
python3 baypiggies_ticket.py --test -v
```

No packages, network access, or credentials are needed to run the demo. In a terminal, press Enter at each question to reveal the next step. Redirect output to get the full transcript without pauses.

## Take-home exercises

**5 minutes: Would you allow this call?** Open [quiz.html](quiz.html) from your local checkout in a browser (on macOS: `open quiz.html`). No server or sign-in is needed. Predict the decision, then look at the reason **and** the ticket state. Try the one-fact change before moving on. Can a call succeed without changing the ticket?

**15 minutes: Catch the lying denial.** Work only in [exercises/lying_denial.py](exercises/lying_denial.py). It uses a disposable dictionary and deliberately starts with a bug; the main demo is unchanged.

1. Run `python3 exercises/lying_denial.py -v`. Both tests pass. Does catching `PermissionError` prove that nothing changed?
2. Under the `Your turn` comment, outside the `with` block, add a test assertion that ticket 42 is still open. Rerun the same command. Which stored value contradicts the exception?
3. Fix `close_ticket` without weakening the new assertion. Rerun: the denied call must leave 42 open **and** the legitimate close must still work. Why would simply refusing every call fail this test suite?

Want a hint after trying it? Compare the order of the check and the write in the main demo’s `close_ticket`.

[Before-and-after code examples](baypiggies-before-and-after.md) show where to assign a job grant, where to enforce it, and how to keep a stale approval from closing an updated ticket.
