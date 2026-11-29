# Minute - Food Delivery Time Estimator

Minute estimates how long a food delivery may take. It uses the delivery distance, weather, traffic level, time of day, vehicle type, food preparation time, and courier experience.

The estimate comes from a model trained on the delivery data in this repository. The app is built with Streamlit and shows the three screens from the Minute design exactly as they were supplied.

![The Estimator screen](docs/screenshots/estimator.png)

## Run the app

You need Python 3.10, 3.11, or 3.12 and an internet connection. In Windows PowerShell, open this folder and run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m src.train
python -m streamlit run app.py
```

On macOS or Linux, the first two lines are `python3 -m venv .venv` and `source .venv/bin/activate`. The rest is the same.

Streamlit will show a local web address, usually http://localhost:8501. Open it in your browser.

The training step saves the chosen model in `models/delivery_time_model.joblib` and its scores in `reports/model_metrics.json`. It also saves each trained model, a table comparing them, and ten example predictions. If you skip the training step, the app trains the model itself the first time it opens.

To run the tests, use:

```powershell
python -m pytest -q
```

GitHub Actions also runs the training command and tests when a change is pushed to the repository.

## Using the app

The app has three screens. The links at the top move between them.

**Estimator.** Pick a sample route or type a pickup and drop-off address, choose the order size, and press **Estimate delivery**. The card below shows the delivery window, the expected arrival time, and how the minutes are shared between the kitchen, the trip, and the handoff at the door.

**Route timeline.** Shows the same estimate step by step. The chips change the courier (bike or car), the time of day (dinner peak or off-peak), and the weather (clear or rain). Each change asks the model for a new estimate. The number in brackets on a chip is what the model says that choice adds or removes.

**Timing factors.** An explanation page from the design. Its text and figures are the design's own wording and are not worked out by the model.

How the screens use the model is explained in [docs/screens.md](docs/screens.md).

## Files in this project

`app.py` - The Streamlit app. It shows the screens and answers them with the model.

`frontend/` - The three Minute screens (`index.html`) and the script that connects their buttons to the app (`minute.js`).

`src/schema.py` - The column names used by the model.

`src/train.py` - Prepares the data, trains a few models, compares them, and saves the best one.

`src/predict.py` - Loads the saved model and uses it to make delivery-time estimates.

`src/estimate.py` - Changes the choices made on the screens into the model's inputs and builds the answer the screens show.

`src/geo.py` - Finds the road distance between two typed addresses.

`src/features.py` - Makes extra columns from the data and checks which inputs matter most.

`data/raw/` - The original delivery dataset with 1,000 rows.

`data/processed/` - A cleaned copy of the dataset, and a copy with the extra columns.

`data/legacy_splits/` - Earlier training and test files from the project.

`notebooks/` - The notebooks used while working with the data and models.

`design/` - The HTML design for the Minute app.

`tests/` - Checks for the data, model, screens, and app.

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

The screens are the supplied Minute design, copied without changes. A test compares them with `design/Minute_UI_reference.html` and fails if they differ. Only the numbers on the screens change, because they now come from the model.

The design asks for addresses and an order size, while the model needs a distance and a preparation time. The app finds the road distance between the two addresses and uses the preparation time that matches the order size. The estimate is not a guaranteed delivery time.

## Earlier project files

The notebooks and CSV files show earlier steps of the project. The original Dave notebook uses an old target column name and chooses a model using test results. The updated notebook points to the training code used by the app. The older notebook and train/test files are kept here for reference; the app does not use them to make predictions.

## More project notes

- [How the project works](docs/architecture.md)
- [How the screens use the model](docs/screens.md)
- [What is in the data](docs/data.md)
- [Extra columns and which inputs matter most](docs/features.md)
- [How the models are trained and checked](docs/modeling.md)
- [Why these tools were used](docs/decisions.md)
- [What the estimate cannot tell you](docs/limitations.md)
- [Test results](docs/testing.md)
- [Project work notes](docs/team-work.md)

## Dataset, design, and map data

The dataset and design were provided for this project. Check that you have permission to share them before reusing them elsewhere. No software license has been added yet.

Typed addresses are looked up with OpenStreetMap services (Nominatim and OSRM). Map data © OpenStreetMap contributors.
