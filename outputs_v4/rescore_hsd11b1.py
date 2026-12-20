#!/usr/bin/env python
"""Stand-alone re-scoring of SMILES with the archived HSD11B1-Score models (run id 20261217-080336-211d19).
usage: python rescore_hsd11b1.py input.csv output.csv    (input needs a 'smiles' column; run in this folder)"""
import sys, json, joblib, numpy as np, pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem, Descriptors, rdMolDescriptors, rdFingerprintGenerator
from rdkit.Chem.MolStandardize import rdMolStandardize
RDLogger.DisableLog("rdApp.*")
DESC_DEFS = [('MolWt', 'Descriptors', 'MolWt', 'Physicochemical'), ('LogP', 'Descriptors', 'MolLogP', 'Physicochemical'), ('TPSA', 'Descriptors', 'TPSA', 'Physicochemical'), ('NumHDonors', 'Descriptors', 'NumHDonors', 'Physicochemical'), ('NumHAcceptors', 'Descriptors', 'NumHAcceptors', 'Physicochemical'), ('NumRotatableBonds', 'Descriptors', 'NumRotatableBonds', 'Physicochemical'), ('NumAromaticRings', 'Descriptors', 'NumAromaticRings', 'Physicochemical'), ('NumAliphaticRings', 'Descriptors', 'NumAliphaticRings', 'Physicochemical'), ('FractionCSP3', 'Descriptors', 'FractionCSP3', 'Physicochemical'), ('HeavyAtomCount', 'Descriptors', 'HeavyAtomCount', 'Physicochemical'), ('RingCount', 'Descriptors', 'RingCount', 'Physicochemical'), ('MolarRefractivity', 'Descriptors', 'MolMR', 'Physicochemical'), ('NumHeteroatoms', 'Descriptors', 'NumHeteroatoms', 'Physicochemical'), ('NumSaturatedRings', 'Descriptors', 'NumSaturatedRings', 'Physicochemical'), ('BalabanJ', 'Descriptors', 'BalabanJ', 'Topological'), ('BertzCT', 'Descriptors', 'BertzCT', 'Topological'), ('Chi0', 'Descriptors', 'Chi0', 'Topological'), ('Chi1', 'Descriptors', 'Chi1', 'Topological'), ('Kappa1', 'Descriptors', 'Kappa1', 'Topological'), ('Kappa2', 'Descriptors', 'Kappa2', 'Topological'), ('Kappa3', 'Descriptors', 'Kappa3', 'Topological'), ('HallKierAlpha', 'Descriptors', 'HallKierAlpha', 'Topological'), ('MaxPartialCharge', 'Descriptors', 'MaxPartialCharge', 'Electronic'), ('MinPartialCharge', 'Descriptors', 'MinPartialCharge', 'Electronic'), ('MaxAbsPartialCharge', 'Descriptors', 'MaxAbsPartialCharge', 'Electronic'), ('NumValenceElectrons', 'Descriptors', 'NumValenceElectrons', 'Electronic'), ('EState_VSA1', 'Descriptors', 'EState_VSA1', 'Electronic'), ('EState_VSA2', 'Descriptors', 'EState_VSA2', 'Electronic'), ('PEOE_VSA1', 'Descriptors', 'PEOE_VSA1', 'Electronic'), ('PEOE_VSA2', 'Descriptors', 'PEOE_VSA2', 'Electronic'), ('SlogP_VSA1', 'Descriptors', 'SlogP_VSA1', 'Electronic'), ('SMR_VSA1', 'Descriptors', 'SMR_VSA1', 'Electronic'), ('VSA_EState1', 'Descriptors', 'VSA_EState1', 'Electronic'), ('LabuteASA', 'Descriptors', 'LabuteASA', 'Electronic'), ('QED', 'Descriptors', 'qed', 'Drug-likeness / added'), ('NumAromaticHeterocycles', 'Descriptors', 'NumAromaticHeterocycles', 'Drug-likeness / added'), ('NumSaturatedHeterocycles', 'Descriptors', 'NumSaturatedHeterocycles', 'Drug-likeness / added'), ('NHOHCount', 'Descriptors', 'NHOHCount', 'Drug-likeness / added'), ('NOCount', 'Descriptors', 'NOCount', 'Drug-likeness / added'), ('NumSpiroAtoms', 'rdMolDescriptors', 'CalcNumSpiroAtoms', 'Drug-likeness / added'), ('NumBridgeheadAtoms', 'rdMolDescriptors', 'CalcNumBridgeheadAtoms', 'Drug-likeness / added'), ('NumAmideBonds', 'rdMolDescriptors', 'CalcNumAmideBonds', 'Drug-likeness / added'), ('FpDensityMorgan1', 'Descriptors', 'FpDensityMorgan1', 'Drug-likeness / added'), ('FpDensityMorgan2', 'Descriptors', 'FpDensityMorgan2', 'Drug-likeness / added'), ('FpDensityMorgan3', 'Descriptors', 'FpDensityMorgan3', 'Drug-likeness / added'), ('RadiusOfGyration', 'rdMolDescriptors', 'CalcRadiusOfGyration', '3D (post-embedding)'), ('Asphericity', 'rdMolDescriptors', 'CalcAsphericity', '3D (post-embedding)'), ('Eccentricity', 'rdMolDescriptors', 'CalcEccentricity', '3D (post-embedding)'), ('InertialShapeFactor', 'rdMolDescriptors', 'CalcInertialShapeFactor', '3D (post-embedding)'), ('NPR1', 'rdMolDescriptors', 'CalcNPR1', '3D (post-embedding)'), ('NPR2', 'rdMolDescriptors', 'CalcNPR2', '3D (post-embedding)'), ('SpherocityIndex', 'rdMolDescriptors', 'CalcSpherocityIndex', '3D (post-embedding)')]
cfg = json.load(open("feature_columns_and_thresholds.json")); MOD = {"Descriptors": Descriptors, "rdMolDescriptors": rdMolDescriptors}
F = {n: getattr(MOD[m], f) for n, m, f, c in DESC_DEFS}; D3 = [n for n, m, f, c in DESC_DEFS if c.startswith("3D")]; D2 = [n for n in F if n not in D3]
lfc = rdMolStandardize.LargestFragmentChooser(); unch = rdMolStandardize.Uncharger(); taut = rdMolStandardize.TautomerEnumerator(); taut.SetMaxTautomers(200); taut.SetMaxTransforms(200)
def standardize(smi):
    m = Chem.MolFromSmiles(smi.split()[0]); m = taut.Canonicalize(unch.uncharge(lfc.choose(m))); Chem.SanitizeMol(m); return Chem.MolToSmiles(m)
def embed(mol, seed, attempts):
    m3 = Chem.AddHs(mol)
    if AllChem.EmbedMolecule(m3, randomSeed=seed, useRandomCoords=True, maxAttempts=attempts) != 0: return None
    try: AllChem.MMFFOptimizeMolecule(m3, maxIters=200)
    except Exception: pass
    return {k: F[k](m3) for k in D3}
gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=cfg["fp_bits"])
def features(smi):
    s = standardize(smi); m = Chem.MolFromSmiles(s); r = {k: F[k](m) for k in D2}; d3 = embed(m, 42, 20)
    for seed in (42, 7, 123, 2024):
        if d3 is not None: break
        d3 = embed(m, seed, 200)
    if d3 is None: return None
    r.update(d3); return np.concatenate([[r[c] for c in cfg["feature_columns"]], gen.GetFingerprintAsNumPy(m)]).astype(float)
df = pd.read_csv(sys.argv[1]); X = [features(s) for s in df.smiles]; ok = np.array([x is not None for x in X]); XX = np.vstack([x for x in X if x is not None])
act = joblib.load("hsd11b1_activity_classifier.joblib"); df["P_active"] = np.nan; df.loc[ok, "P_active"] = act.predict_proba(XX)[:, 1] if hasattr(act, "predict_proba") else act.decision_function(XX)
sc = [joblib.load(f"hsd11b1_selectivity_classifier_{n}.joblib") for n in cfg["selectivity_classifiers"]]; df["P_selective"] = np.nan; df.loc[ok, "P_selective"] = np.mean([m.predict_proba(XX)[:, 1] if hasattr(m, "predict_proba") else m.decision_function(XX) for m in sc], axis=0)
df["scored_3D_ok"] = ok; df.to_csv(sys.argv[2], index=False); print("scored", int(ok.sum()), "of", len(df))
