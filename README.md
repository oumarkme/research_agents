# research_agents

Genomics know-how for Claude: 91 skills that help with bioinformatics, genetics, genomics, and breeding in any organism.

Status: stable · Version: 2.15.0 · License: GPL-3.0-or-later · Research use only · Plugin: `bioinfo-lab`

Ask Claude a research question in plain language and the matching skill loads. Each skill states the decision criteria and failure modes for its task, looks up version-sensitive facts instead of answering from memory (`current-methods-lookup`), and says how to verify the result. It covers sequencing QC and variant calling, human variant interpretation, breeding and genomic prediction, microbial and pathogen genomics, phylogenetics, omics assays, statistics, data stewardship, and scientific writing.

It adds six agents, each behind one forked skill, and one hook that enforces the version and commit rules; no servers or settings. It never edits your `CLAUDE.md` or `settings.json` unless you run `/bioinfo-lab:lab-setup` and approve the change.

## Install

Claude Code:

```text
/plugin marketplace add oumarkme/research_agents
/plugin install bioinfo-lab@research_agents
```

Claude web app: Customize > Plugins > Add > Add marketplace, enter `oumarkme/research_agents`, select `bioinfo-lab`. Skills work in chat, Cowork, and Claude Code.

Update: type `/bioinfo-lab:update`. It compares versions and prints the commands to run.

## Quick start

Describe the task. To call a skill directly, use `/bioinfo-lab:<skill>`; `/bioinfo-lab:start-here` lists what is available.

```text
Rank my 300 wheat lines for yield with genomic prediction, and tell me how to validate it.
```

Expected behavior (not yet tested end to end): Claude loads `quantitative-genetics` and `genomic-prediction`, states the objective and a validation scheme that avoids relatives straddling folds, then names the baseline model and the metrics to report.

More examples:

| You ask | Skills that load |
|---|---|
| "Call structural variants from 30x nanopore data." | `sv-cnv-calling`, `long-read-ont-pacbio` |
| "Classify this BRCA2 variant." | `variant-interpretation` |
| "Assemble this bacterial isolate and find resistance genes." | `bacterial-genome-assembly-annotation`, `amr-genotype-phenotype` |
| "Build a species tree and test for selection." | `phylogenetic-inference`, `species-tree-and-selection` |
| "/bioinfo-lab:lab-setup" (typed by you; it never loads on its own) | `lab-setup` |
| "Make slides for a 10-minute talk." (PowerPoint by default, HTML on request) | `slides`, `plotting` |

## Office files

The `office-files` skill uses the official document skills (`docx`, `xlsx`, `pptx`) when your session lists them, and Python libraries otherwise. The plugin does not depend on them. PowerPoint decks made with `slides` are always built from the slide template with `python-pptx`; HTML decks use the template's reveal.js file.

To add the official skills (skip this if they already appear in your session):

```text
/plugin marketplace add anthropics/skills
/plugin install document-skills@anthropic-agent-skills
```

* The bundle also includes a `pdf` skill and adds about 760 tokens to every session (estimate from `claude plugin details`, 2026-12-01).
* The official skills expect their own tools, such as the `docx` and `pptxgenjs` npm packages, `openpyxl`, and LibreOffice.
* For the Python route: `pip install python-docx openpyxl pandas python-pptx`.

## What is inside

| Part | Skills |
|---|---|
| Sequencing and calling | QC and demultiplexing, short-read germline, somatic, SV and CNV, repeat expansions, long reads, exome and panels, difficult genes |
| Human genetics | variant interpretation, annotation, rare-disease prioritization, pharmacogenomics, clinical pipeline validation |
| Breeding and non-human genomes | quantitative genetics, genomic prediction, field-trial GWAS, polyploids, livestock QC, reduced representation |
| Microbial and evolution | bacterial and fungal genomes, AMR, pangenomes, pathogen epidemiology, metagenomics, trees, selection, orthology |
| Omics and statistics | RNA-seq, methylation, proteomics, study design, association studies, batch effects |
| Engineering | workflows and containers, HPC sizing, failed jobs, profiling, tests and CI, storage |
| Conduct and writing | ethics, data stewardship, trusted sources, writing, humanizer, translation, plots, slides, Office files, README, `git-versioning` |
| Forked skills | `fact-lookup`, `literature-review`, `long-analysis-job`, `independent-review`, `code-check`, `second-opinion` run in their own context, each with one plugin agent |
| Setup | `lab-setup` audits and improves your own `CLAUDE.md` and `settings.json` (global, project, local), with a backup and your approval before any write |

The full list with example requests is in [`skill-map.md`](plugins/bioinfo-lab/skills/start-here/references/skill-map.md).

### Agents and delegation

Skills supply the know-how; agents set the model, effort, and tools. Most work stays in your main session with skills. Six jobs that need a different tier or a fenced tool set run as plugin agents, each started by one forked skill. The main session starts them on its own when a skill's trigger fits; you do not switch models by hand:

| Agent | Skill that starts it | Model, effort | Tools | Preloaded skills |
|---|---|---|---|---|
| `fact-checker` | `fact-lookup` | sonnet, low | web, read | `lab-rules`, `current-methods-lookup`, `trusted-sources` |
| `literature-reviewer` | `literature-review` | sonnet, medium | web, read | `lab-rules`, `trusted-sources` |
| `reviewer` | `independent-review` | opus, high | read-only, web fetch, Bash for checks | `lab-rules`, `genomics-pitfalls`, `trusted-sources` |
| `code-reviewer` | `code-check` | opus, high | read-only, Bash for git and tests | `lab-rules`, `coding-style`, `genomics-pitfalls` |
| `consultant` | `second-opinion` | opus, high | read-only, web, Bash for small experiments | `lab-rules`, `coding-style`, `genomics-pitfalls`, `troubleshooting-failed-jobs` |
| `pipeline-runner` | `long-analysis-job` | sonnet, medium | all | `lab-rules`, `genomics-pitfalls`, `sequencing-pipelines`, `troubleshooting-failed-jobs` |

`lab-team` explains when to use these, Claude Code's built-in `Explore`, `Plan`, `general-purpose`, and `web-fetch`, and `/code-review`. A subagent starts with no conversation history, and multi-agent runs use many times the tokens of a single chat, so delegate only parallel or bulky work. The Claude web app's chat ignores plugin agents, so the six forked skills there run without their agent's model, effort, and tool settings (not tested); Cowork and Claude Code load them.

### Clean git history

`git-versioning` keeps the version as `vx.x.x`: every fix +0.0.1, every new function +0.1.0, +1.0.0 only when you ask. Before each commit its `check_bump.py` compares the staged version with the last commit and the README and changelog. Claude commits finished, checked work on its own without asking and never pushes unless you say so. The plugin's `git_guard` hook enforces this: it blocks a commit without a one-step bump, with the new version missing from the README or changelog, or with Claude attribution, and every `git push`, `gh pr create`, and major bump waits for your approval unless your latest message already asked for it. Repositories without a version file are not touched. The `git-versioning` skill also gives each new project a GPL-3.0-or-later `LICENSE` and a README written for strangers, and keeps Claude out of commits, pull requests, and tracked files. Claude Code adds attribution by default, so also set this in your own `settings.json`:

```json
{ "attribution": { "commit": "", "pr": "", "sessionUrl": false } }
```

### Suggested models

Write and debug with Sonnet as the main model (`/model sonnet`, effort medium). Three skills then hand work to Opus on their own: `code-check` after a code change, `independent-review` before results are shared, and `second-opinion` when the same error survives two fixes or a design choice is stuck. For analysis design and interpretation, Opus as the main model works too.

## Design principles

1. As few restrictions as possible; the model does what it is good at.
2. No handling of environment, safety, resource limits, privacy, or reply language. You set those in your own `CLAUDE.md`.
3. One hook only, the git guard that enforces `git-versioning`. No other hooks, no `userConfig`, plugin `settings.json`, permission rules, or site-specific values.
4. One setup skill, `lab-setup`, which proposes changes to your own files and writes only what you approve.
5. You own your data decisions.

## Limits

* Skills are guidance, not validated pipelines. No skill has been tested end to end on real data, and the eval suite in `evals/` has not been run.
* Instructions are advice, not enforcement, except the version and commit rules, which the git guard hook enforces in Claude Code and Cowork (the web app's chat ignores hooks). Any other rule that must never be skipped belongs in a hook or permission rule in your own settings; `lab-setup` can draft it.
* Claude Code fits skill descriptions into a small share of the context window (1% when this was written) and drops descriptions that do not fit (names stay). Descriptions here are kept short to fit; if `/doctor` reports dropped descriptions, raise `skillListingBudgetFraction` (check the current setting name in the Claude Code settings reference).
* Policy items taken from secondary sources (ICMJE and Springer Nature AI rules, data-protection and access-and-benefit-sharing law) must be checked against the official text.
* Some sites block scripts (OMIM, UK Biobank, TAIR); use a browser.
* Model aliases (`sonnet`, `opus`) in agent frontmatter follow the latest model of that family on purpose.

## Contributing

* Layout: `plugins/bioinfo-lab/skills/<name>/SKILL.md`, `plugins/bioinfo-lab/agents/<name>.md`, `.claude-plugin/`, `tests/`, `evals/` (outside the installed plugin; see `evals/README.md`), `docs/removed-rules.md`, `.github/workflows/ci.yml`.
* A skill needs `name` equal to its folder and a `description` under 400 characters that leads with the trigger and ends with "Not for ... (other-skill)". Keep `SKILL.md` short; put detail in `references/`.
* Check with `claude plugin validate .` in `plugins/bioinfo-lab` and `python -m pytest plugins/bioinfo-lab/tests -q`. CI also runs `.github/scripts/check_metadata.py`, which checks versions, front matter, skill names and pointers, agents and the skills they name, named files, skill counts, and description and line limits.
* Bump the version in `plugin.json`, this README, and `CHANGELOG.md` together. Open an issue for bugs or requests.

## References

Mulder, N. J., et al. (2018). The development and application of bioinformatics core competencies to improve bioinformatics training and education. *PLOS Computational Biology, 14*(2), e1005772. https://doi.org/10.1371/journal.pcbi.1005772

Claude documentation: [marketplaces](https://code.claude.com/docs/en/plugin-marketplaces), [skills](https://code.claude.com/docs/en/skills), [subagents](https://code.claude.com/docs/en/sub-agents), [plugin evals](https://code.claude.com/docs/en/plugin-evals).

## License

Copyright (C) 2026 Jen-Hsiang Ou

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version. It is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License in `LICENSE` for details.

Versions up to 2.14.0 were released under the MIT License.
