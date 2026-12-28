# Awesome AI Antibody Design

[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![Weekly paper check](https://github.com/partrita/awesome-ai-antibody-design/actions/workflows/update-papers.yml/badge.svg)](https://github.com/partrita/awesome-ai-antibody-design/actions/workflows/update-papers.yml)
[![License: CC0-1.0](https://img.shields.io/badge/license-CC0--1.0-lightgrey)](LICENSE)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)](CONTRIBUTING.md)

A curated map of **open-source models, datasets and tools for computational antibody design** —
structure prediction, de novo binders, affinity maturation, developability, and the benchmarks
that keep them honest.

This list is aimed at people who actually run these tools: every entry links to code or data
you can download, and each section says what the method is *for* rather than repeating the
abstract. A GitHub Action checks bioRxiv/medRxiv preprints and PubMed every week and opens a
pull request with new candidates, so the list does not quietly rot.

> **Scope** — antibody, nanobody and biologics engineering with machine learning. General
> protein-folding resources are included only when they are routinely used for antibodies.
> Commercial closed-source platforms are out of scope.

## Contents

- [Structure prediction & antibody modelling](#structure-prediction--antibody-modelling)
- [De novo design & generative models](#de-novo-design--generative-models)
- [Affinity maturation & sequence optimisation](#affinity-maturation--sequence-optimisation)
- [Developability, humanisation & liabilities](#developability-humanisation--liabilities)
- [Datasets & benchmarks](#datasets--benchmarks)
- [Open tools & utilities](#open-tools--utilities)
- [Weekly paper candidates](#weekly-paper-candidates)
- [Contributing](#contributing)

---

## Structure prediction & antibody modelling

| Project | What it gives you | Notes |
| --- | --- | --- |
| [AlphaFold 3](https://github.com/google-deepmind/alphafold3) | Joint structure prediction for protein–ligand–nucleic-acid complexes | Reference implementation; weights require a request. Strong on antibody–antigen complexes, but check the licence before commercial use. |
| [Boltz](https://github.com/jwohlwend/boltz) | Open reimplementation of AlphaFold3-style structure prediction | Permissive MIT licence, trains and runs locally; a practical default when AF3 access is a problem. |
| [Chai-1](https://github.com/chaidiscovery/chai-lab) | Complex structure prediction with antibody-oriented evaluations | Ships evaluation code for antibody–antigen benchmarks alongside the model. |
| [IgFold](https://github.com/Graylab/IgFold) | Fast antibody structure prediction from sequence | Seconds per antibody; no MSA required. Good baseline for VH/VL modelling. |
| [ImmuneBuilder](https://github.com/brennanaba/ImmuneBuilder) | ABodyBuilder2 / NanoBodyBuilder2 / TCRBuilder2 | Predicts heavy–light pairing and nanobody structures; simple Python API. |
| [DeepAb](https://github.com/RosettaCommons/DeepAb) | Antibody Fv structure prediction with Rosetta refinement | Older but still a useful comparison point in papers. |

## De novo design & generative models

| Project | What it gives you | Notes |
| --- | --- | --- |
| [RFdiffusion](https://github.com/RosettaCommons/RFdiffusion) | Diffusion-based protein backbone design, including binder design | The base model behind many antibody-binder workflows; motif scaffolding is the usual entry point. |
| [RFantibody](https://github.com/RosettaCommons/RFantibody) | Antibody-specific RFdiffusion fine-tune | Generates VHH/Fv binders against a target epitope; the reference pipeline for de novo antibody design. |
| [ProteinMPNN](https://github.com/dauparas/ProteinMPNN) | Sequence design for a fixed backbone | Standard second step after RFdiffusion; also used for CDR redesign. |
| [DiffAb](https://github.com/luost26/diffab) | Diffusion model for CDR sequence–structure co-design | Antibody-specific; useful for CDR loop design and infilling. |
| [dyMEAN](https://github.com/THUNLP-MT/dyMEAN) | End-to-end full-atom antibody design | Designs CDRs against an antigen with an explicit epitope objective. |
| [IgLM](https://github.com/Graylab/IgLM) | Conditional antibody language model for sequence generation | Generates heavy/light chains conditioned on species and chain type. |
| [ESM-3](https://github.com/evolutionaryscale/esm) | Protein language model with structure-conditioned generation | General protein model; frequently used as an antibody sequence prior and for embeddings. |
| [ProGen2](https://github.com/salesforce/progen) | Family of protein language models for sequence generation | Useful baseline for unconditional/conditional sequence design. |

## Affinity maturation & sequence optimisation

| Project | What it gives you | Notes |
| --- | --- | --- |
| [AntiFold](https://github.com/oxpig/AntiFold) | Antibody-specific inverse folding | Predicts sequences that fit an antibody structure; strong for CDR optimisation. |
| [AbLang2](https://github.com/oxpig/AbLang2) | Paired antibody language model | Rescoring and infilling of VH/VL pairs; easy to fine-tune for affinity campaigns. |
| [ProteinMPNN](https://github.com/dauparas/ProteinMPNN) | Inverse folding with fixed backbone | Not antibody-specific, but widely used for paratope optimisation with restraints. |

## Developability, humanisation & liabilities

| Project | What it gives you | Notes |
| --- | --- | --- |
| [BioPhi](https://github.com/Merck/BioPhi) | Antibody humanisation (Sapiens) and humanness scoring (OASis) | Open-source platform with a web UI and CLI; useful as a first pass before liability review. |
| [abYsis](https://www.bioinf.org.uk/abysis/) | Numbering, humanness and liability analysis | Web service from UCL; handy for a second opinion on sequence liabilities. |
| [abcat](https://github.com/partrita/abcat) | VH/VL numbering plus constant-domain isotype, allele and allotype calling | IMGT/Kabat/Chothia/AHo schemes and CDR boundaries; useful when the constant region matters. |

> Developability prediction is the least standardised part of this list. If you maintain a
> model or dataset with a public licence, please open a PR — see [CONTRIBUTING.md](CONTRIBUTING.md).

## Datasets & benchmarks

| Resource | What it gives you | Notes |
| --- | --- | --- |
| [SAbDab](https://opig.stats.ox.ac.uk/webapps/sabdab-sabpred/sabdab) | Structural antibody database | Curated PDB structures with antigen, species and affinity annotations; the reference set for structure benchmarks. |
| [OAS](https://opig.stats.ox.ac.uk/webapps/oas/) | Observed Antibody Space | Hundreds of millions of unpaired/paired antibody sequences from repertoire studies; the main pretraining corpus. |
| [PLAbDab](https://github.com/oxpig/PLAbDab) | Patent and literature antibody database | Sequences paired with binding data extracted from patents and papers; complements SAbDab for affinity tasks. |
| [IEDB](https://www.iedb.org/) | Immune epitope database | Epitope–receptor data useful for antigen-side analysis and benchmarking. |
| [RCSB PDB](https://www.rcsb.org/) | All public structures | Filter by antibody keywords or use SAbDab for a curated subset. |

## Open tools & utilities

| Tool | What it gives you | Notes |
| --- | --- | --- |
| [ANARCI](https://github.com/oxpig/ANARCI) | Antibody numbering and species/chain assignment | The engine under many other tools; IMGT, Kabat, Chothia, Martin and AHo schemes. |
| [AbNumber](https://github.com/prihoda/abnumber) | Python wrapper for antibody numbering | Convenient with Biopython; good for scripts and notebooks. |
| [abcat](https://github.com/partrita/abcat) | Extended V- and C-domain analysis | Adds isotype/subclass and allotype calls on top of ANARCI numbering. |
| [3Dmol.js / py3Dmol](https://github.com/3dmol/3Dmol.js) | Browser and notebook molecular viewer | The quickest way to put an interactive antibody structure in a README or notebook. |
| [ImmuneBuilder](https://github.com/brennanaba/ImmuneBuilder) | Antibody/nanobody structure prediction | Also usable as a library for batch modelling. |

---

## Weekly paper candidates

<!-- weekly-papers:start -->
<!-- generated by scripts/fetch_papers.py at 2026-12-28 10:59 KST; do not edit by hand -->

_Latest 5 candidates from the automated search._

- **[Decoding monoclonal antibody viscosities via chemical interaction fingerprints](https://pubmed.ncbi.nlm.nih.gov/43177870/)** — Wei T, Wang H, Zhu J  
  *mAbs*, 2027 Dec 3 · relevance 3 · `pubmed`
- **[A mouse model with inducible fate labeling of germinal center B cells for improved antibody discovery](https://pubmed.ncbi.nlm.nih.gov/43228361/)** — Shinoda K, McDaniel J, Brannstrom K  
  *mAbs*, 2027 Dec · relevance 3 · `pubmed`
- **[Prevention of Ad5 inter-fiber clamping by Gas6–Axl 2:2 complexes with a nanobody targeting the minor site is proposed to enhance cDC1 licensing to unlock durable CD8⁺ T cell memory](https://doi.org/10.21203/rs.3.rs-12121184/v2)** — Yashin A.  
  *Research Square*, 2026-12-24 · relevance 3 · `preprint`
- **[Fun-Ab uses yeast display to discriminate and enrich agonistic single-domain antibodies](https://doi.org/10.21203/rs.3.rs-12046340/v1)** — Zabavnik¹ N, Medina¹ T, Barzilai¹ S, Rotemberg¹ O, Otmi¹ S, Cohen¹ B, Helman¹ D.  
  *Research Square*, 2026-12-23 · relevance 6 · `preprint`
- **[A Novel Humanized Anti-Cell Surface Plectin Antibody Displays Potent Anti-Tumor Activity in Cholangiocarcinoma](https://doi.org/10.20944/preprints202612.2299.v1)** — Wolf CL, Lees S, Burton R, Krawitz D, Crawford H, Reilley MJ, Kelly KA.  
  *Preprints.org*, 2026-12-22 · relevance 4 · `preprint`

<!-- weekly-papers:end -->

The bot searches bioRxiv/medRxiv preprints (through Europe PMC) and PubMed for terms such as
*antibody design*, *nanobody*, *antibody language model*, *affinity maturation* and
*developability*. It scores hits by
keyword coverage, deduplicates by DOI, and opens a pull request that touches only
`data/papers.json` and the block above. Nothing is merged automatically: a human decides
whether an entry belongs in the curated tables.

## Contributing

Entries are accepted by pull request. Please read [CONTRIBUTING.md](CONTRIBUTING.md) for the
one-line format, inclusion criteria and the checklist we ask for (open licence, working link,
at least one peer-reviewed or preprint reference).

If you would rather not edit Markdown, open an
[Add a resource](https://github.com/partrita/awesome-ai-antibody-design/issues/new?template=add-resource.yml) issue and a maintainer will do it.

## Licence

[CC0-1.0](LICENSE) — the list is public domain. Each linked project keeps its own licence;
check it before commercial use.
