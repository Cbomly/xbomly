---
description: Check a cryptography change for anything new that is broken or quantum-vulnerable
argument-hint: "[folder]"
---

Use the pq-migrate skill's verify step on the folder the user named, or on the whole repository if they named none. Use this when someone else, or another agent, has already changed the cryptography.

Scan the code as it is now with Xbomly. If an earlier scan from this repository is kept outside it, compare the two. If there is none, ask the user for the earlier state to compare with, or report the current scan on its own and say so.

Change no code. Reply with anything new that is broken or quantum-vulnerable, anything that moved, and anything that improved.
