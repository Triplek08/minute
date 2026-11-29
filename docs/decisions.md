# Technology and design decisions

| Choice | Reason |
| --- | --- |
| Python | Matches the team's notebooks and the machine-learning ecosystem already used. |
| Pandas | Reads and validates the tabular CSV and forms feature frames for the model. |
| scikit-learn `Pipeline` and `ColumnTransformer` | Keep imputation, encoding, scaling, and prediction together; prevent train/test preprocessing drift. |
| Linear Regression baseline | Simple, interpretable reference that tests whether a mostly linear relationship is sufficient. |
| Random Forest Regressor | Captures nonlinear interactions without requiring manual feature scaling for tree splits. |
| Cross-validation plus a separate validation split | Tune candidate forests without consulting the final test set and choose candidates before the final evaluation. |
| MAE for selection | States the typical absolute error directly in minutes; RMSE and R² remain supporting metrics. |
| Streamlit | Provides a runnable Python UI with a short setup path and no separate frontend build system. |
| Joblib artifact | Saves the fitted preprocessing and estimator as one deployable Python object. |
| GitHub Actions | Repeats training and checks on every push and pull request. |
| Monochrome Minute design | Follows the supplied HTML: restrained color, generous spacing, rounded surfaces, typographic ETA, factor explanations. |

## Changes from earlier work

The team cleaning notebook split before filling missing values and created one-hot CSVs; the general intent was good. But separate hand-generated splits are easy to mismatch with the model, and app inference would need to recreate their exact dummy-column order. The canonical workflow now fits all preprocessing within the estimator pipeline and saves that pipeline.

The Member 7 notebook uses `TARGET_COLUMN = "Delivery_Time"`; the actual file uses `Delivery_Time_min`. It also selected the recommended model using test MAE, which uses the test set for model selection. The canonical script corrects the target name via a shared schema and chooses on validation MAE before a single final test evaluation.

The supplied UI reference hashes typed address strings into a pseudo-distance and estimates the rest with fixed arithmetic. That is useful as a visual prototype but is not a route calculation or trained prediction. The implemented UI accepts the actual dataset fields and calls the saved model. Its order-size tiers are also replaced with preparation time because the data contains no item counts.
