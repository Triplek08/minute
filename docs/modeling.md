# Modeling and evaluation

## Prediction task

This is supervised regression: the input is the seven observed trip/order fields, and the target is `Delivery_Time_min`. `Order_ID` is excluded because a unique record identifier has no useful general relationship to delivery duration and can encourage leakage.

## Preprocessing

Preprocessing lives in a scikit-learn `Pipeline` and `ColumnTransformer`. Numeric values are median-imputed and standardized. Standardization helps linear regression optimize across differently scaled numeric features; tree models do not depend on scaling, but sharing a pipeline keeps model handling consistent. Categorical values are imputed with the most common training category and one-hot encoded. `handle_unknown="ignore"` lets inference tolerate an unseen category without crashing.

Every imputer, scaler, and encoder is fitted inside the pipeline. During cross-validation, scikit-learn clones and fits the pipeline separately for each fold. This avoids learning medians, modes, scales, or category sets from validation folds.

## Splits and model choice

The fixed seed is 42. First, 20% of rows are isolated as the final test set. The remaining 80% is divided into 640 training rows and 160 validation rows (for the supplied 1,000-row dataset). Candidate models are a linear regression baseline, a 250-tree random forest baseline, and a random forest selected by randomized search over tree count/depth/split/leaf settings. The search uses five-fold shuffled cross-validation over only the 640 training rows and minimizes MAE.

The three fitted candidates are compared on the 160 validation rows; the lowest validation MAE selects the model. The selected pipeline is refit on the combined training and validation rows, then evaluated on the held-out 200-row test set. The test set does not tune parameters or choose among candidates. A new change to model selection should preserve this isolation.

## Metrics

- **MAE (minutes):** Mean absolute difference between predicted and observed minutes. The primary metric because it is readable as average absolute error.
- **RMSE (minutes):** Square root of mean squared error. It has the same units as the target and weights large misses more heavily than MAE.
- **R²:** Fraction of target variance explained relative to predicting the test-set mean; it can be negative when a model performs poorly.

`reports/model_metrics.json` stores validation candidate metrics, the selected model, tuning parameters, and final test metrics. Use those actual outputs in reports. Do not quote example scores that have not been produced by the current code and dataset.

## Saved artifact

`models/delivery_time_model.joblib` stores the fitted full pipeline and metadata. The app loads that artifact and sends a one-row dataframe in canonical raw feature names. Do not manually one-hot encode form inputs in the UI. Rebuild the artifact after changing the feature schema, preprocessing, training data, or library versions.

## Reproducibility

The data split, shuffled cross-validation, estimator, and randomized search all use seed 42. Dependency bounds live in `requirements.txt`; exact installed versions can be captured with `python -m pip freeze` for a particular release. A model score is not a promise for new cities or future conditions.
