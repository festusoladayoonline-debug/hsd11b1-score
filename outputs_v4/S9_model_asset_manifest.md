# S9. Model asset manifest (run 20261217-080336-211d19)

| file | bytes | sha256 (first 16) | object |
|---|---|---|---|
| hsd11b1_activity_classifier.joblib | 8910286 | cf7aeb8ef32c5c4b | Pipeline (prep/est) |
| hsd11b1_activity_regressor.joblib | 1125866 | c317cf84777cd09c | Pipeline (prep/est) |
| hsd11b1_selectivity_classifier_RandomForest.joblib | 933726 | de036be329a56452 | Pipeline (prep/est) |
| hsd11b1_selectivity_classifier_XGBoost.joblib | 339681 | 4292596b33cc87ff | Pipeline (prep/est) |
| hsd11b1_selectivity_classifier_SVM.joblib | 133257 | cbe01864f7b98f21 | Pipeline (prep/est) |
| hsd11b1_selectivity_classifier_LogisticRegression.joblib | 100141 | 238cfa8bbe45a72b | Pipeline (prep/est) |
| hsd11b1_selectivity_classifier_kNN.joblib | 180689 | 6e2e8dfffda5be30 | Pipeline (prep/over/est) |
| hsd11b1_selectivity_regressor_RandomForest.joblib | 3947734 | 3dca126cba7f2e11 | Pipeline (prep/est) |
| hsd11b1_selectivity_regressor_XGBoost.joblib | 400807 | faa5b9e7ca6436fe | Pipeline (prep/est) |
| hsd11b1_selectivity_regressor_SVR.joblib | 154393 | 44093a6b92ccbe6c | Pipeline (prep/est) |
| hsd11b1_selectivity_regressor_Ridge.joblib | 99829 | 454083ed023d1957 | Pipeline (prep/est) |
| hsd11b1_selectivity_regressor_kNN.joblib | 155873 | e3ba68234c745a94 | Pipeline (prep/est) |

Load with `joblib.load` under scikit-learn 1.6.1 / imbalanced-learn 0.14.2. Feature order and thresholds: feature_columns_and_thresholds.json. End-to-end re-scoring: rescore_hsd11b1.py (verified on 10 test compounds; see S9_model_reload_verification.csv). Selectivity score = mean over the listed classifiers; SI = mean over the five regressors.
