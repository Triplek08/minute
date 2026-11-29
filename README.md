# Minute - Food Delivery Time Estimator

Minute estimates how long a food delivery may take. It uses the distance, weather, traffic level, time of day, vehicle type, food preparation time, and courier experience from the order.

The app uses a model trained on the delivery data in this repository. It does not find routes from addresses or check live traffic. Enter the distance in kilometres and choose the other details yourself.

## Run the app

You need Python 3.10, 3.11, or 3.12. In Windows PowerShell, open this folder and run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m src.train
python -m streamlit run app.py
```

Streamlit will show a local web address, usually http://localhost:8501. Open it in your browser.

The training step saves the model in `models/delivery_time_model.joblib` and its scores in `reports/model_metrics.json`. These files can be made again by running the training command.

To run the tests, use:

```powershell
python -m pytest -q
```

GitHub Actions also runs the training command and tests when a change is pushed to the repository.

## Files in this project

`app.py` - The Streamlit app that takes order details and shows an estimate.

`src/schema.py` - The column names used by the model.

`src/train.py` - Prepares the data, trains a few models, compares them, and saves the best one.

`src/predict.py` - Loads the saved model and uses it to make a delivery-time estimate.

`data/raw/` - The original delivery dataset with 1,000 rows.

`data/processed/` - A cleaned copy of the dataset.

`data/legacy_splits/` - Earlier training and test files from the project.

`notebooks/` - The notebooks used while working with the data and models.

`design/` - The HTML design for the Minute app.

`tests/` - Checks for the data, model, and app.

`docs/` - More notes about how the app and model work.

## Data used by the model

The dataset has 1,000 rows and nine columns. `Order_ID` identifies each order, so it is not used to make predictions. The model predicts `Delivery_Time_min` from these seven columns: `Distance_km`, `Weather`, `Traffic_Level`, `Time_of_Day`, `Vehicle_Type`, `Preparation_Time_min`, and `Courier_Experience_yrs`.

Some rows are missing weather, traffic, time of day, or courier experience. The model fills in missing number values with the middle value and missing category values with the most common value. These values are learned from training data when the model is trained.

More details about the columns are in [docs/data.md](docs/data.md).

## How model training works

The data is split into training, validation, and test groups. The training group is used to fit the models. Three model options are compared: linear regression, a random forest, and a tuned random forest. The validation group helps choose which one to use. The test group is kept aside until the end so it can give a final check of the selected model.

The main score is MAE. It tells us the average size of the prediction error in minutes. RMSE gives more weight to larger errors, and R-squared gives another view of how well the model fits the data. The scores can change if the data or split changes, so check `reports/model_metrics.json` for the results from your run.

More details are in [docs/modeling.md](docs/modeling.md).

## App design

The app uses a simple black-and-white style based on the Minute design file. The dataset does not include order size, so the app asks for food preparation time instead. It asks for distance directly because the project does not have a map or route service. The estimate is not a guaranteed delivery time.

## Earlier project files

The notebooks and CSV files show earlier steps of the project. The original Dave notebook uses an old target column name and chooses a model using test results. The updated notebook points to the training code used by the app. The older notebook and train/test files are kept here for reference; the app does not use them to make predictions.

## More project notes

- [How the app is set up](docs/architecture.md)
- [What is in the data](docs/data.md)
- [How the models are trained and checked](docs/modeling.md)
- [Why these tools were used](docs/decisions.md)
- [What the estimate cannot tell you](docs/limitations.md)
- [Project work notes](docs/team-work.md)

## Dataset and design

The dataset and design were provided for this project. Check that you have permission to share them before reusing them elsewhere. No software license has been added yet.
