# Tells, ranked by evidence

Rank matters. Fix tier 1 first, treat tier 2 as a prompt to look, and apply tier 3 as house style.

## Tier 1: measured in published text

| Tell | Evidence | Rewrite |
|---|---|---|
| Excess style words (verbs and adjectives such as *delves, underscores, showcasing, pivotal, intricate, crucial*) | 15.1 million PubMed abstracts; ratio to expected 2024 use: *delves* 28.0, *underscores* 13.8, *showcasing* 10.7 (Kobak et al., Science Advances 2025, read via arXiv 2406.07016). | Use the plain verb or the field's term. Check the date of `era-words.md`. |
| Present participial clause at the end of a sentence ("..., highlighting the need for ...") | 5.3 times the human rate in GPT-4o text (Reinhart et al., PNAS 2025, arXiv 2410.16107). | Split into two sentences, or cut the clause if it adds no fact. |
| Nominalizations ("the implementation of the filtering") | 2.1 times the human rate in GPT-4o text (same study). | Use the verb: "we filtered". |
| Several marker words in one passage | The words co-occur far more in 2024 than in 2022 (arXiv 2509.09596, abstract only). | One word proves nothing; a cluster is worth a full rewrite of the paragraph. |

## Tier 2: community-observed, no frequency data

From the Wikipedia field guide "Signs of AI writing", which says these are observations and not proof, and from open humanizer skills that build on it. Treat each as a prompt to ask whether the sentence says anything specific. Structures tend to outlast word habits, so check them before words.

### Fix on one sighting

| Tell | Example | Fix |
|---|---|---|
| Denied claim nobody made: "not X but Y", "not just X", "Y rather than X", or split over two sentences | "The filter is not a formality. It is the analysis." | State Y. Keep the contrast when X is a belief the reader holds or both halves inform. |
| Closing line that restates the paragraph or announces its meaning | "That difference matters." | Cut it. |
| Staged run-up | "Here's the thing", "The real question is", "Let's dive in" | Start with the claim. |
| Saying that sounds deep | "At its core, QC is a question of trust." | Name the specific claim. |
| Defense against an objection or option that appears nowhere else, often left from an earlier draft | "One might be tempted to merge the batches, but ..." | Cut, unless a reader would weigh that option. |
| Residue from the chat or tool | "I hope this helps", knowledge-cutoff disclaimers, `INSERT_URL`, `2025-XX-XX`, `oaicite`, `utm_source=chatgpt.com` | Delete, and check the nearby claim and reference. |

### Fix when several appear together

* Rule of three used by reflex; several sentences with the same opening; stacked qualifiers ("could potentially suggest").
* Inflated significance ("a testament to", "plays a pivotal role") and sales words.
* *Serves as / stands as / features / boasts* where *is* or *has* works.
* Vague attribution ("studies show") with no citation.
* Vague connection that hides the relation ("was associated with the consortium"): name the role, or keep the wording if the source says no more.
* Text for the wrong reader: it re-explains what the reader already knows, narrates how the document was made, or repeats the heading in the first sentence.
* Paragraphs of near-equal length; every sentence the same length. The lint script measures the second.

### Academic prose

* Stock opening ("In recent years, X has attracted increasing attention"): open with the gap or the result.
* Unquantified breadth ("extensive experiments", "a wide range of datasets"): give the count and names.
* A contribution list that restates the aim: each item names a result.
* A run of citations with no stated reason: say what the closest work did, and keep every citation unless the author agrees to drop one.
* A verb stronger than the evidence ("proves", "demonstrates"): ask the author before changing claim strength.

## Tier 3: house style

These come from the plugin's house rules and have weak or contested evidence. Keep them for consistency.

* No em dashes. Rates differ by model and the sources conflict (arXiv 2603.27006, preprint), so this is a style choice. Use a comma, colon, parentheses, or two sentences. Wikipedia now files dash overuse as a historical sign and reports that recent models avoid dashes, so a dash-free text is no evidence of a human writer. En dashes in ranges and names (Hardy–Weinberg) stay.
* Sentence-case headings; no emoji; no bold lead-in on every bullet; no decorative bullets.
* Straight quotes in plain files.

## Not tells

* Agentless passives in Methods ("reads were filtered"): GPT-4o used them at about half the human rate.
* Words that are frequent in the field: *variant calling, read depth, heritability*. Repeat a technical term instead of swapping a synonym; synonym swaps create "tortured phrases" such as "fake neural organization".
* Ordinary words with high absolute counts (*potential, findings*).
* Statistical and field senses: *robust* standard errors, *significant* with its test, a variant *associated with* a trait.
* Calibrated hedges (*suggests, may*) that match the evidence.
* A contrast whose two halves both carry information ("we used a mixed model rather than PCA covariates").

## What to add

* Exact numbers, units, versions, parameters, sample sizes, file names, citations.
* The author's decision and its reason ("We dropped 3 accessions below 5× coverage").
* Plain connectors (*but, so, because, then*) in place of formal transitions.
* Short sentences next to longer ones, without forcing it. Say it once and stop.

Self-test: read each paragraph aloud. If a sentence sounds like a brochure, an essay, or a chatbot, rewrite it from the author's facts.

## Sources

Checked 2026-12-01. Wording and examples here are our own.

* Wikipedia, "Signs of AI writing" (community advice page; read in part). https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
* blader/humanizer v4.0.0 (MIT; read). https://github.com/blader/humanizer
* AIScientists-Dev/academic-humanizer v0.3.3 (read; the academic items). https://github.com/AIScientists-Dev/academic-humanizer
