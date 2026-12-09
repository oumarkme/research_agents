# bioinfo-lab

Skills for bioinformatics, genetics, genomics, and breeding across all organisms (research use only), as a Claude plugin: 91 skills that look up current methods (`current-methods-lookup`) and verify results, from quantitative genetics and genomic prediction to pathogen epidemiology, phylogenetics, variant interpretation, data stewardship, research ethics, and the daily work of calling, annotation, omics assays, and cluster jobs. Six agents (`fact-checker`, `literature-reviewer`, `reviewer`, `code-reviewer`, `consultant`, `pipeline-runner`) set the model, effort, and tools for the six forked skills; `lab-team` explains them and Claude Code's built-in `Explore`, `Plan`, and `general-purpose`.

The plugin runs one hook, a git guard that enforces the version and commit rules of `git-versioning` (no one-step bump, no commit; every push asks you); it starts no MCP servers and has no telemetry; the network is used only for the web lookups that skills and their agents make, the update check, and the slide-template download. Skills load in chat, Cowork, and Claude Code; the agents load in Cowork and Claude Code only. Office files use the official document skills when available and Python otherwise ([details](https://github.com/oumarkme/research_agents#office-files)).

```text
/plugin marketplace add oumarkme/research_agents
/plugin install bioinfo-lab@research_agents
```

The plugin does not handle environment, safety, resource limits, privacy, or reply language; set those in your own `CLAUDE.md` and `settings.json` (`/bioinfo-lab:lab-setup` audits both). See the repository README for the design principles and development notes.
