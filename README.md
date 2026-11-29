# Minute — Delivery Time Estimator

Minute is a small, reproducible machine-learning project that estimates food delivery duration from distance, weather, traffic, time of day, vehicle type, preparation time, and courier experience. It includes a Streamlit interface, a scikit-learn training pipeline, the supplied dataset and notebooks, automated checks, and detailed project notes.

The app uses the actual supervised model trained from the provided dataset. It does not geocode addresses, query live traffic, or invent an ETA from a fixed formula. Enter route distance in kilometres and select the known conditions.

## Quick start

Use Python 3.10–3.12. From the repository root:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m src.train
streamlit run app.py
```

The training command writes `models/delivery_time_model.joblib` and `reports/model_metrics.json`. These generated artifacts are ignored by Git and can be recreated from the raw CSV. Streamlit prints a local URL; open it in your browser.

Run the automated checks with:

```bash
python -m pytest -q
```

The GitHub Actions workflow installs dependencies, trains the model from the checked-in dataset, and runs the same tests on pushes and pull requests.

## Repository map

```text
app.py                          Streamlit estimator UI
src/schema.py                   Canonical model input and target names
src/train.py                    Cleaning, splitting, model selection, evaluation, artifact writing
src/predict.py                  Artifact loading and prediction validation
data/raw/                       Original supplied 1,000-row CSV
data/processed/                 Supplied cleaned CSV
data/legacy_splits/              Supplied one-hot encoded split CSVs
notebooks/                      Supplied Colab notebooks, retained for project history
design/                         User-supplied HTML UI reference
tests/                          Data, inference, and training tests
docs/                           Method, data, UI, and decision documentation
```

## Data and target

The raw file contains 1,000 rows and nine columns. `Order_ID` is an identifier and is excluded from model features. `Delivery_Time_min` is the numeric target. The seven predictors are `Distance_km`, `Weather`, `Traffic_Level`, `Time_of_Day`, `Vehicle_Type`, `Preparation_Time_min`, and `Courier_Experience_yrs`.

The raw dataset has 30 missing entries in each of `Weather`, `Traffic_Level`, `Time_of_Day`, and `Courier_Experience_yrs`. The model pipeline imputes these values during fit: median for numeric features and most frequent value for categories. The imputers are fitted within cross-validation folds and training data only. Unknown category values at prediction time are safely ignored by the one-hot encoder.

See [the data guide](docs/data.md) for definitions and [the modeling notes](docs/modeling.md) for the full workflow and interpretation.

## Model workflow

1. Validate the target and required columns; drop the identifier and duplicate feature/target rows.
2. Split into training, validation, and final test partitions using a fixed random seed.
3. Fit a linear regression, a baseline random forest, and a tuned random forest candidate. Tune the forest only with five-fold cross-validation on the training partition.
4. Select the candidate using validation MAE. Refit it on training plus validation data.
5. Evaluate the selected model once on the untouched test partition and save the complete preprocessing/model pipeline.

MAE is the primary selection metric because it is directly interpretable in minutes. RMSE highlights larger errors; R² describes explained variance. Report values from `reports/model_metrics.json`; scores are data- and split-specific and should not be hard-coded into presentations. Details and limitations are in [modeling.md](docs/modeling.md).

## UI and design fidelity

The Streamlit UI follows the supplied Minute HTML direction: monochrome surfaces, Alata/Instrument Sans/Source Code Pro typography, pill-shaped action, high-contrast ETA, and explanatory factor cards. It uses preparation minutes rather than the reference’s order-size tiers because the dataset has no item count or order size. It asks for distance directly because the supplied code's address hashing is only a visual simulation and is not a valid route calculation. It describes MAE as average test error rather than a guaranteed delivery window.

## Notes on supplied project files

The supplied cleaning notebook and intermediate CSVs are preserved to document the team's work. `Member_7_Dave.ipynb` is a repaired notebook entry point to the canonical pipeline; the originally submitted notebook is retained as `Member_7_Dave_original.ipynb`. The original used `TARGET_COLUMN = "Delivery_Time"` while the actual target is `Delivery_Time_min`, and selected the model using test results. The archived one-hot splits are not used by the app because they do not contain raw feature categories needed for consistent inference.

## Further documentation

- [Architecture and setup](docs/architecture.md)
- [Data dictionary and quality](docs/data.md)
- [Modeling and evaluation](docs/modeling.md)
- [Technology choices](docs/decisions.md)
- [Limitations and responsible interpretation](docs/limitations.md)
- [Team task mapping](docs/team-work.md)

## License and provenance

No license was supplied with the dataset or design. Confirm permission to redistribute those materials before publishing the repository publicly. Add a project license only after the contributors choose one.
