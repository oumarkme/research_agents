---
name: lab-team
description: 'Use before delegating to a subagent or planning multi-step work: which agent or forked skill fits and how to brief it. Not for the review itself (independent-review).'
---

# Delegation

Delegation is optional. A subagent starts with a fresh context (no conversation history, no skills you already loaded) and returns only a summary. It still spends its own tokens: multi-agent runs used about 15 times the tokens of a chat (Anthropic, 2025). Delegate work that is parallel, breadth-first, or produces bulky output; keep dependent steps in the main session.

## Which agent

Most work stays in the main session with skills. This plugin ships six agents, each behind one forked skill: the agent sets the model, effort, and tools, and preloads the skills it needs. Claude Code's built-in agents cover the rest:

| Job | Use |
|---|---|
| Find files, read logs, check job output, run tests (read-only) | `Explore` |
| Plan a large change or analysis before doing it | `Plan` |
| Multi-step work or web research in its own context | `general-purpose` |
| Read known URLs | `web-fetch` |
| Version-sensitive facts from the web | skill `fact-lookup` (agent `fact-checker`: sonnet, low, web and read tools) |
| Literature search with verified citations | skill `literature-review` (agent `literature-reviewer`: sonnet, medium, web and read tools) |
| Heavy sequencing run with a log | skill `long-analysis-job` (agent `pipeline-runner`: sonnet, medium, all tools) |
| Independent check of claims, numbers, or a blind variant call | skill `independent-review` (agent `reviewer`: opus, high, read-only) |
| Review a code change before calling it done | skill `code-check` (agent `code-reviewer`: opus, high, read-only); `/code-review` on request |
| Stuck: the same error after two fixes, or a design choice you cannot settle | skill `second-opinion` (agent `consultant`: opus, high, read-only) |

Forked skills take the whole task as their argument, start with no history, and wait for the result. The plugin agents already load `lab-rules`, so the brief need not repeat it. For a built-in agent, pass `model` (an alias such as `haiku`, `sonnet`, `opus`) and `effort` per call when a job needs a different tier. `Explore` may run on a strong model, so pass `model: haiku` for plain searches. If a result is poor: sharper brief, then more effort, then a stronger model.

## Brief

The subagent sees nothing of this conversation; the prompt must stand alone. Include what applies:

* Objective in one sentence, and the decisions already made.
* Exact inputs: paths, IDs, versions, and any lookup results (URL, version, date).
* Output: format, destination path, and what "done" means in checkable terms.
* The skills to call by name (a subagent can load any plugin skill with the Skill tool but does not know which one you want) and, for a built-in agent, the rules it needs from `lab-rules`.
* For an independent review: only the specification, files, and evidence, never your conclusion.

Split by file or by question; never let two agents edit the same file. For multi-session work, point to `PROGRESS.md` (`analysis-log`).

## Check each return

* The promised files exist and are not empty.
* One key number recomputes from the raw input.
* Each cited PMID or DOI is labeled `verified`; treat `snippet` and `blocked` as unverified.
* On a partial return, extend the task or re-brief; after the same failure twice, do it in the main session.

Example sequences by workflow: `${CLAUDE_SKILL_DIR}/references/playbooks.md`. Sources: `${CLAUDE_SKILL_DIR}/references/competency-map.md`, `${CLAUDE_SKILL_DIR}/references/design-basis.md`.
