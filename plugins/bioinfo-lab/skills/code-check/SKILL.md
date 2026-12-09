---
name: code-check
description: 'Use after a non-trivial code change (new function, changed logic, bug fix, pipeline step) and before calling it done or committing: independent review of the diff on a stronger model. Skip typos, formatting, and docs. Not for analysis claims or numbers (independent-review).'
context: fork
agent: bioinfo-lab:code-reviewer
background: false
---

# Code check

Task: $ARGUMENTS

The task names what the change is for and where it is (uncommitted work, a branch, or files). It does not include the author's view of whether it is correct.

1. Get the diff: `git diff HEAD` for uncommitted work, otherwise `git diff <base>...HEAD`, or the named files. Read each changed function in full, and its callers when the change alters inputs, outputs, or errors.
2. Look for bugs: wrong conditions, off-by-one, unhandled empty or missing input, swallowed errors, and the `genomics-pitfalls` classes (0- vs 1-based coordinates, genome build, contig names, REF/ALT, sample order, leakage).
3. Check removed behavior: for each deleted guard, check, or test, find where the new code covers it.
4. Run the existing tests that cover the change, if there are any, and read what they assert. Note missing tests for the new behavior.
5. Report style only where it breaks `coding-style` or hides a bug.

Return the verdict first (`accept`, `accept after fixes`, or `reject`) in one sentence, then findings ranked blocker, major, minor, each with file:line, a concrete failing input or scenario, and a one-line fix. End with what you did not review. Change no file.
