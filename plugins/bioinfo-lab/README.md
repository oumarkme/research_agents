# bioinfo-lab

Skills for bioinformatics, genetics, genomics, and breeding across all organisms (research use only), as a Claude plugin: 89 skills that look up current methods (`current-methods-lookup`) and verify results, from quantitative genetics and genomic prediction to pathogen epidemiology, phylogenetics, variant interpretation, data stewardship, research ethics, and the daily work of calling, annotation, omics assays, and cluster jobs. It ships no agents of its own; `lab-team` explains how to use Claude Code's built-in `Explore`, `Plan`, `general-purpose`, and `/advisor`.

The plugin runs no hooks, starts no MCP servers, and has no telemetry; the network is used only for lookups you request, the update check, and the slide-template download. Skills load in chat, Cowork, and Claude Code. Office files use the official document skills when available and Python otherwise ([details](https://github.com/oumarkme/research_agents#office-files)).

```text
/plugin marketplace add oumarkme/research_agents
/plugin install bioinfo-lab@research_agents
```

The plugin does not handle environment, safety, resource limits, privacy, or reply language; set those in your own `CLAUDE.md` (`/bioinfo-lab:claude-md-setup` helps). See the repository README for the design principles and development notes.
