# Data licences and attribution

This file summarises the terms that apply to the data in this repository. Please verify the current terms on the providers' sites before redistributing; this is not legal advice.

| Material | Location | Licence / terms |
|---|---|---|
| ChEMBL bioactivity exports (targets CHEMBL4235 and CHEMBL3746, ChEMBL release 37) | `data/HSD11B1_*.csv`, `data/HSD11B2_*.csv` | Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0), as stated by ChEMBL (https://www.ebi.ac.uk/chembl/). Attribute ChEMBL (EMBL-EBI) and cite the ChEMBL database paper. Share-alike applies to redistributed and adapted data. |
| Broad Drug Repurposing Hub compound table (Broad Repurposing Hub 2026-08) | `data/repurposing_hub.csv` | Distributed by the Broad Institute (https://repo-hub.broadinstitute.org/); the Hub data is provided for non-commercial research use; cite Corsello et al., Nat Med 2017;23:405-408. |
| Curated tables, scores, predictions and figures derived from the above | `outputs_v4/` | Derived from ChEMBL data, therefore offered under CC BY-SA 3.0 (or a later compatible version) with attribution to ChEMBL and to this repository. |
| Trained models (`*.joblib`) | `outputs_v4/` | MIT (code-like artefacts); they were trained on ChEMBL-derived data, so please also credit ChEMBL when you use them. |
| Source code and scripts | `notebook/`, `tools/`, `outputs_v4/rescore_hsd11b1.py` | MIT (`LICENSE`). |

**Required attribution for ChEMBL data:** ChEMBL, European Molecular Biology Laboratory - European Bioinformatics Institute (EMBL-EBI). Release 37, accessed 2026-08-20.
