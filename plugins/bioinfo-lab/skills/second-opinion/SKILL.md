---
name: second-opinion
description: 'Use when stuck mid-task: the same error or failing test after two fix attempts, a fix that keeps breaking something else, or a design choice you cannot settle. A stronger model diagnoses and names the next step. Not for reviewing a finished change (code-check).'
context: fork
agent: bioinfo-lab:consultant
background: false
---

# Second opinion

Task: $ARGUMENTS

The task states the goal, what was tried and in what order, the exact error messages or failing output, and the files, logs, and commands involved. If any of these is missing, find it in the files before diagnosing.

1. Reproduce or confirm the failure from the evidence: read the error in full, the code path it points to, and the inputs. Do not assume the earlier diagnosis was right.
2. List the likely causes, ranked, with the evidence for and against each. Look past the symptom: wrong assumption about the data, version or environment mismatch, `genomics-pitfalls` classes, or a design that fights the tool.
3. For a design choice, compare at most three options on correctness, effort, and risk, and pick one.
4. If a cause can be confirmed cheaply (a grep, a print, a small run in a temporary directory), do it.

Return the diagnosis first in one or two sentences, then the single next step to take, how to tell whether it worked, and the fallback if it does not. Add the ranked causes with evidence. Say what you could not check. Change no project file.
