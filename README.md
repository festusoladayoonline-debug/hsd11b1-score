# HSD11B1-Score: leakage-controlled benchmark of 11β-HSD1 activity and HSD11B1/HSD11B2 selectivity models

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.XXXXXXX.svg)](https://doi.org/10.5281/zenodo.XXXXXXX) <!-- replace XXXXXXX after the first Zenodo release -->

Code, data and all outputs for the manuscript **"Machine-learning models of 11β-HSD1 potency and HSD11B1/HSD11B2 selectivity under leakage control: a benchmark with applicability-domain-limited drug-repurposing triage"** (Ogungbemiro, Labulo, Okunlola, Anebi, Olajide, Tsegba, Mangse; under review).

Everything reported in the paper comes from **one archived execution** of one notebook (run ID `20261217-080336-211d19`; Google Colab; 3.7 h; seed 42). Every table, figure and supplementary file is in `outputs_v4/`, and every number in the manuscript was checked mechanically against those files with `tools/audit_numbers.py`.

## What the study found (headline results, all from `outputs_v4/`)
- **Data:** 3,207 HSD11B1 and 162 HSD11B2 compounds with exact IC50 values (ChEMBL 37, binding assays only); 138 compounds with exact values for both isoforms form the primary selectivity set.
- **Activity classification (test set, n = 614, cluster-disjoint):** ROC-AUC 0.760 (95% CI 0.636–0.855), PR-AUC 0.936 against a no-skill value of 0.842. A descriptor-only logistic regression (ROC-AUC 0.780) and a Tanimoto nearest-neighbour model (0.753) performed comparably.
- **Selectivity:** consensus ROC-AUC 0.85 (95% CI 0.64–0.94) in repeated cluster-grouped cross-validation; observed HSD11B1 potency alone gives 0.80. A selectivity model that beats potency or chemotype is **not** demonstrated.
- **Repurposing screen:** primary tier (launched drugs inside both applicability domains and above both thresholds) contains **0** compounds; results are exploratory hypotheses, not candidates.

## Repository layout
```
.
├── README.md                  this file
├── LICENSE                    MIT licence for the code
├── DATA_LICENSE.md            licences and attribution for the data and derived outputs
├── CITATION.cff               citation metadata (GitHub "Cite this repository")
├── .zenodo.json               metadata used by Zenodo when archiving a release
├── requirements.txt           package versions recorded in the run manifest
├── notebook/
│   └── HSD11B1_Score_v4_complete_revision_pipeline_finished.ipynb   executed notebook (the record of the run)
├── data/                      the three input files the notebook loads (see below)
├── outputs_v4/                every output of the archived run (tables, figures, models, manifest)
│   ├── figures/               Figures F1-F12 as PNG and PDF
│   ├── derived/               derived_numbers.csv
│   └── *.csv, *.md, *.json, *.joblib, rescore_hsd11b1.py, ...
└── tools/                     number-audit and run-comparison scripts
```

## Input data (`data/`)
| File | Content | Source |
|---|---|---|
| `HSD11B1_CHEMBL4235_11-beta-hydroxysteroid_dehydrogenase_1.csv` | ChEMBL bioactivity export, target CHEMBL4235 (11β-HSD1) | ChEMBL web interface, release 37, exported 2026-08-20; filters: standard type IC50, units nM, assay type B or F |
| `HSD11B2_CHEMBL3746_11-beta-hydroxysteroid_dehydrogenase_type_2.csv` | ChEMBL bioactivity export, target CHEMBL3746 (11β-HSD2) | same |
| `repurposing_hub.csv` | Broad Drug Repurposing Hub compound table | Broad Institute Drug Repurposing Hub (Broad Repurposing Hub 2026-08) |

SHA-256 checksums recorded by the run (`outputs_v4/run_manifest.json`):
```
0969080a7ba6c52b72183f1450bf4fb8f546a9ce6c323f1203f0fa90700f1753  HSD11B1_CHEMBL4235_11-beta-hydroxysteroid_dehydrogenase_1.csv
0409da9f30437beb1c83c96e4b001d37e1626ad804524f880b823d24f631e559  HSD11B2_CHEMBL3746_11-beta-hydroxysteroid_dehydrogenase_type_2.csv
```
Check yours with `sha256sum data/*.csv` (Linux/macOS) or `Get-FileHash data\*.csv -Algorithm SHA256` (Windows PowerShell). `repurposing_hub.csv  38e7a4c885cf9d164ac57ddbb61dc322c8c88c24351899da3dd5b0f051ccc5c0`

## Reading the results without running anything
Open `outputs_v4/INDEX.md` (list of every artefact), `outputs_v4/table_provenance.csv` (artefact → analysis module), `outputs_v4/manuscript_tables.md` (Tables 1-10 as in the paper) and `outputs_v4/figures/`. `outputs_v4/S_reviewer_coverage_report.csv` shows which requested analysis each file answers. Supplementary file numbering (S1-S13) is explained in the paper and in `outputs_v4/INDEX.md`.

## Re-running the analysis
The notebook was run once, top to bottom, on Google Colab (Linux-6.6.159+-x86_64-with-glibc2.39; Python 3.13.18). Re-running takes about 3.7 h on a free Colab CPU instance.
**Colab:** upload the notebook and the three files in `data/` to the Colab file panel (or mount Drive), then edit only the configuration cell (`CHEMBL_RELEASE`, `CHEMBL_EXPORT_DATE`, `HUB_VERSION_NOTE`) and *Run all* once.
**Local:** 
```bash
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd notebook
HSD_DATA=../data HSD_OUT=../outputs_rerun jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 HSD11B1_Score_v4_complete_revision_pipeline_finished.ipynb
```
(Windows PowerShell: set `$env:HSD_DATA="../data"; $env:HSD_OUT="../outputs_rerun"` first.) Notes: the output folder must be empty (the notebook stops otherwise: one run, one folder); never set `HSD_FAST=1` for a real run (it is a smoke-test mode that subsamples the data); numerical results should match `outputs_v4/` to the last printed digit except for stochastic details (e.g. SHAP means differ by at most 0.0004 between two executions).

## Using the trained models
```bash
cd outputs_v4
python rescore_hsd11b1.py my_compounds.csv scored.csv     # input needs a 'smiles' column
```
The script standardises the structure, computes descriptors and fingerprints exactly as in the run and returns `P_active` and `P_selective`. **It does not apply the applicability domain**; use `feature_columns_and_thresholds.json` and `ad_reference_fingerprints.npz` (nearest-neighbour similarity to the training and paired sets; the paper uses a minimum Tanimoto similarity of 0.40 for activity and 0.35 to the paired set for selectivity). Predictions for compounds outside the domain are extrapolations. Models were saved with scikit-learn 1.6.1 and imbalanced-learn 0.14.2; use these versions to load them. `S9_model_reload_verification.csv` documents that the saved models reproduce the in-memory predictions.

## Verification tools (`tools/`)
- `audit_numbers.py <outputs_v4> <text file>`: lists every number in a manuscript or letter that cannot be found in the run's output files.
- `make_derived_numbers.py <outputs_v4>`: writes `derived/derived_numbers.csv` (counts and differences used in the text with their formulas).

## Important limitations
Public bioactivity data are small, heterogeneous and dominated by a few chemical series; the paired selectivity set contains 138 compounds from 33 similarity clusters and 30 documents. No prospective experimental validation was performed. The repurposing results are hypotheses, not evidence of efficacy or safety, and must not be used for clinical decisions. See the paper's Section 4.7.

## Licences and citation
Code: MIT (`LICENSE`). Data and derived outputs: see `DATA_LICENSE.md` (ChEMBL-derived files are CC BY-SA 3.0 and must be attributed). To cite, use the DOI badge above (Zenodo) or GitHub's "Cite this repository" button (`CITATION.cff`), and cite the paper when it is published.

## Contact
Corresponding author: Felix O. Okunlola, felix.okunlola@nileuniversity.edu.ng
