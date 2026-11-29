# Minute - Food Delivery Time Estimator

Minute estimates how long a food delivery may take. It uses the delivery distance, weather, traffic level, time of day, vehicle type, food preparation time, and courier experience.

The estimate comes from a model trained on the delivery data in this repository. The app is built with Streamlit and shows the three screens from the Minute design exactly as they were supplied.

![The Estimator screen](docs/screenshots/estimator.png)

## Run the app

You need Python 3.10 or newer and an internet connection. Any newer version works, so you do not need a particular one.

### Step 1: Get the project

On the repository page, click the green **Code** button, then **Download ZIP**. Right-click the downloaded file and choose **Extract All**. Open the extracted folder until you can see `app.py` and `run_app.bat`. This is the project folder.

If you use Git, you can run `git clone https://github.com/leviXD-cmd/minute.git` instead.

### Step 2 on Windows: the easy way

Double-click **`run_app.bat`** in the project folder. If Windows asks whether you want to run it, choose **Run**.

The first time, it installs what the app needs and trains the model. This takes a few minutes. After that the app opens in your browser. Next time it starts straight away.

### Step 2 on Windows: by hand

The commands must be run **inside the project folder**. The easiest way to get there: open the project folder in File Explorer, click the address bar at the top, type `powershell`, and press Enter.

Check the line you are typing on. It should end with the project folder's name, for example `minute-main>`. If it ends with `System32>`, you are in the wrong place.

Then run these four lines, one at a time:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m src.train
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### Step 2 on macOS or Linux

Open a terminal in the project folder and run:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m src.train
.venv/bin/python -m streamlit run app.py
```

### What happens next

Streamlit shows a local web address, usually http://localhost:8501, and opens it in your browser. The first time, Streamlit may ask for your email. Just press Enter to skip it.

The training step saves the chosen model in `models/delivery_time_model.joblib` and its scores in `reports/model_metrics.json`. It also saves each trained model, a table comparing them, and ten example predictions. If you skip the training step, the app trains the model itself the first time it opens.

### If it does not start

| What you see | What it means | What to do |
| --- | --- | --- |
| `No suitable Python runtime found` | The command asked for one exact Python version, and you have a different one. | Use `py -m venv .venv`, with no version number. |
| `Could not open requirements file`, `No module named 'src'`, or `File does not exist: app.py` | PowerShell is not in the project folder. | Open PowerShell in the project folder as shown above. Type `dir` and check that `app.py` is in the list. |
| `Activate.ps1 is not recognized`, or `running scripts is disabled on this system` | These come from an activate step in older instructions. | Skip that step. The commands above do not need it. |
| `py is not recognized` | Python is not installed. | Install it from https://www.python.org/downloads/ and tick **Add python.exe to PATH** in the installer. Then open a new PowerShell window. |
| `No module named streamlit` | The install line did not finish. | Run the `pip install` line again from the project folder. |
| The app opens but looks plain, with no fonts or spacing | There is no internet connection. | Connect to the internet and refresh the page. |

### Run the tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

On macOS or Linux, use `.venv/bin/python -m pytest -q`.

GitHub Actions also trains the model and runs the tests on Linux and Windows when a change is pushed to the repository.

## Using the app

The app has three screens. The links at the top move between them.

**Estimator.** Pick a sample route or type a pickup and drop-off address, choose the order size, and press **Estimate delivery**. The card below shows the delivery window, the expected arrival time, and how the minutes are shared between the kitchen, the trip, and the handoff at the door.

**Route timeline.** Shows the same estimate step by step. The chips change the courier (bike or car), the time of day (dinner peak or off-peak), and the weather (clear or rain). Each change asks the model for a new estimate. The number in brackets on a chip is what the model says that choice adds or removes.

**Timing factors.** An explanation page from the design. Its text and figures are the design's own wording and are not worked out by the model.

How the screens use the model is explained in [docs/screens.md](docs/screens.md).

## Files in this project

`app.py` - The Streamlit app. It shows the screens and answers them with the model.

`run_app.bat` - Double-click this on Windows to set up and start the app.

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
