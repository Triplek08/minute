# Team work mapping

This repository organizes the nine responsibilities in the supplied project brief into a reproducible deliverable:

1. **Problem/features:** README and `docs/data.md` define the task, target, and valid predictors.
2. **Data acquisition:** `data/raw/Food_Delivery_Times.csv` and its dictionary are included.
3. **EDA:** The supplied `notebooks/Cleaning_EDA_Split.ipynb` is retained. Its written findings belong to the original notebook and should be rerun if reporting new values.
4. **Cleaning/preprocessing:** `src/train.py` validates data and fits imputation/encoding within each training fold.
5–6. **Regression models:** Linear Regression and Random Forest candidates are built in `src/train.py`.
7. **Evaluation/tuning:** Validation selection, cross-validation search, held-out metrics, and `reports/model_metrics.json` are produced by the training command.
8–9. **UI/integration:** `app.py` calls the same serialized pipeline through `src/predict.py`.

The original Member 7 submission is preserved as `notebooks/Member_7_Dave_original.ipynb`; the replacement `notebooks/Member_7_Dave.ipynb` uses the canonical path. The shared source of truth for feature names is `src/schema.py`.
