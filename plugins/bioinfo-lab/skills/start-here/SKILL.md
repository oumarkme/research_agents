---
name: start-here
description: 'Use when a user asks what this plugin can do, where to start, or which skill to use, or when the request is vague. Not for delegation (lab-team).'
---

# Start here

Skills look up current methods and verify results. For bulk work, planning, and review, use Claude Code's built-in agents (`Explore`, `Plan`, `general-purpose`) or the forked skills (`fact-lookup`, `literature-review`, `long-analysis-job`, `independent-review`, `code-check`, `second-opinion`, each run by one of this plugin's six agents); see `lab-team`.

This plugin supports research in bioinformatics, genetics, genomics, and breeding on any organism: human, animal, plant, microbial, viral, fungal, and wild populations. Ask only if the organism, goal, or data would change the route (no data yet is fine). Infer the user's level from their words; no programming skill is required.

By need (full table in `references/skill-map.md`):

* Calling and QC: `run-qc-and-demultiplexing`, `short-read-germline-calling`, `sv-cnv-calling`, `long-read-ont-pacbio`, `genome-assembly-and-curation`.
* Human variants: `rare-disease-prioritization`, `variant-interpretation`.
* Breeding: `quantitative-genetics`, `genomic-prediction`, `plant-field-trial-gwas`.
* Microbial: `bacterial-genome-assembly-annotation`, `pathogen-genomic-epidemiology`, `metagenomics`.
* Evolution: `phylogenetic-inference`, `species-tree-and-selection`.
* Omics: `rna-seq-and-splicing`, `methylation-and-epigenomics`, `proteomics-metabolomics-integration`.
* Engineering: `workflow-engines-and-containers`, `hpc-resource-planning`, `troubleshooting-failed-jobs`.
* Statistics: `study-design`, `omics-statistics-and-batch`, `association-studies`.
* Conduct: `research-ethics`, `data-stewardship`, `open-science-reproducible-paper`.

Other routes: `translator`, `plotting`, `literature-review`, `analysis-log` (long work), `lab-team` (delegation), `lab-setup` (your CLAUDE.md and settings.json files).

Single-cell and nf-core: the optional separate bio-research plugin, if installed (`bio-research:single-cell-rna-qc`, `bio-research:scvi-tools`, `bio-research:nextflow-development`); otherwise use `sequencing-pipelines` and `current-methods-lookup`.

