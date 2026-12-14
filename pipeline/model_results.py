"""Model results copied from the executed notebook (Sections 3-5).
Retraining every model takes several minutes, so the dashboard reads the
notebook's own outputs. Re-run the notebook and update this file to refresh."""

REG_VALIDATION = {  # Section 4.2, validation set (Jan-Aug 2023): [MAE_MW, MAPE_pct, R2]
    "Linear regression": [4044.7, 2.265, 0.916], "Ridge (alpha=10)": [4045.5, 2.265, 0.916],
    "Bagging (50 trees)": [4554.0, 2.474, 0.887], "Extra trees (200)": [4637.6, 2.511, 0.882],
    "Random forest (200)": [4710.8, 2.551, 0.879], "Gradient boosting (300)": [4901.5, 2.649, 0.873],
    "Decision tree (depth 12)": [5049.7, 2.741, 0.861], "AdaBoost (100)": [5255.7, 2.842, 0.859],
    "HistGradientBoosting": [5345.7, 2.878, 0.853], "KNN (k=15)": [6676.4, 3.608, 0.786],
    "Seasonal naive (lag 168)": [8827.6, 4.921, 0.630],
}

REG_TEST = {  # Section 4.5, held-out test set (Sep 2023 - Apr 2024)
    "Ridge (alpha=10)": {"MAE": 3881.6, "RMSE": 5429.1, "MAPE": 2.199, "R2": 0.934},
    "Linear regression": {"MAE": 3890.7, "RMSE": 5453.6, "MAPE": 2.205, "R2": 0.933},
    "Random forest (200)": {"MAE": 4728.0, "RMSE": 6595.1, "MAPE": 2.565, "R2": 0.902},
    "Seasonal naive (lag 168)": {"MAE": 7693.6, "RMSE": 10308.5, "MAPE": 4.351, "R2": 0.761},
}

PEAK_CLASSIFIERS = {  # Section 3.3
    "Logistic regression": {"accuracy": .953, "precision": .844, "recall": .879, "F1": .861, "ROC_AUC": .986},
    "Decision tree (depth 8)": {"accuracy": .915, "precision": .684, "recall": .913, "F1": .782, "ROC_AUC": .941},
    "KNN (k=25)": {"accuracy": .796, "precision": .447, "recall": .927, "F1": .603, "ROC_AUC": .906},
}

IMBALANCE = {  # Section 4.1, state shortage days
    "No resampling": {"accuracy": .966, "precision": .561, "recall": .080, "F1": .140, "PR_AUC": .300},
    "Class weight": {"accuracy": .938, "precision": .287, "recall": .544, "F1": .376, "PR_AUC": .320},
    "Undersampling": {"accuracy": .940, "precision": .298, "recall": .559, "F1": .389, "PR_AUC": .336},
    "Oversampling": {"accuracy": .937, "precision": .282, "recall": .536, "F1": .370, "PR_AUC": .319},
    "SMOTE": {"accuracy": .938, "precision": .286, "recall": .539, "F1": .373, "PR_AUC": .319},
}

CV_FOLDS = {  # Section 4.4, 4-fold time-series CV, MAE in MW
    "Ridge": [3842.6, 3591.2, 3465.9, 3685.4], "Decision tree": [4001.3, 4598.6, 4437.2, 4671.9],
    "Random forest": [3190.0, 4132.7, 3684.5, 4308.6], "Tuned HistGB": [3706.5, 4738.3, 4161.1, 4695.1],
}
