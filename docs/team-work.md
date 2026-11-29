# Project work notes

These notes show where each task from the group work plan can be found in the repository.

| Member | Task | Where it is |
| --- | --- | --- |
| 1 | Problem, objectives, and feature work | The README explains the problem and the goal. `src/features.py` makes the extra columns and checks which inputs matter most. The data with the extra columns is `data/processed/engineered_delivery_data.csv`. [features.md](features.md) explains each column and the findings. |
| 2 | Dataset | The original CSV is in `data/raw/`. The notebook `notebooks/Cleaning_EDA_Split.ipynb` loads and inspects it. [data.md](data.md) explains each column. |
| 3 | Exploring the data | `notebooks/Cleaning_EDA_Split.ipynb` has the charts and the written findings (part 9). |
| 4 | Cleaning and preparation | The same notebook checks for missing values and duplicates, fills missing values, changes categories into numbers, and splits the data. The cleaned data is in `data/processed/` and the split files are in `data/legacy_splits/`. `src/train.py` repeats these steps inside the model so the app uses the same ones. `src/features.py` lists the unusual delivery times. |
| 5 | Linear regression | `src/train.py` trains it and saves it as `models/linear_regression.joblib`. Example predictions are in `reports/sample_predictions.csv`. |
| 6 | Random forest | `src/train.py` trains it and saves it as `models/random_forest.joblib`. Example predictions are in the same file. |
| 7 | Checking and tuning the models | `src/train.py` works out MAE, RMSE, and R-squared, tunes the random forest, and picks the best model. The comparison table is `reports/model_comparison.csv` and the full results are in `reports/model_metrics.json`. [modeling.md](modeling.md) explains the method and gives the result. |
| 8 | App screens | `app.py` and `frontend/` show the Minute design in Streamlit. Screenshots are in `docs/screenshots/`. |
| 9 | Connecting the model | `src/predict.py` loads the model, `src/estimate.py` prepares the inputs, and `app.py` joins them to the screens. The tests are in `tests/` and the results are in [testing.md](testing.md). |

The files in `models/` and `reports/` are made by `python -m src.train` and `python -m src.features`. They are not stored in the repository, so run those commands first.

The original Member 7 notebook is saved as `notebooks/Member_7_Dave_original.ipynb`. The newer `notebooks/Member_7_Dave.ipynb` points to the training code used in this project. `src/schema.py` holds the column names used by the app and model.

## Not in the repository

- The presentation slides.
- Each member's own explanation of their part for the presentation.
- The notebooks do not have saved outputs. Run them to see the charts and tables.
