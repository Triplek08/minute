# How the project works

## What happens when you use the app

1. The training script reads the delivery CSV.
2. It cleans a few basic data problems and splits the rows into groups for training, checking, and final testing.
3. It trains and compares a few models.
4. It saves the model that did best on the checking data.
5. The Streamlit app loads that saved model and shows the three Minute screens.
6. When someone asks for an estimate, the screens send their choices to the app. The app changes them into the model's inputs, asks the model, and sends the numbers back to the screens.

The main files are:

- `src/schema.py` keeps the column names in one place, so the app and training code use the same names.
- `src/train.py` reads the data, prepares it, trains the models, checks their scores, and saves the result.
- `src/predict.py` loads the saved model and checks the information sent to it.
- `src/estimate.py` changes the choices on the screens into the model's inputs and builds the answer.
- `src/geo.py` finds the road distance between two typed addresses.
- `frontend/index.html` holds the three screens from the design. `frontend/minute.js` connects their buttons to the app.
- `app.py` shows the screens in Streamlit and answers them.

The saved model also includes the steps used to fill in missing values and change category names into numbers. This means the app prepares new orders the same way the training code did.

[screens.md](screens.md) explains how each choice on the screens becomes a model input.

## Running it on your computer

Use Python 3.10 or newer. Follow the steps in the main README. On Windows, double-clicking `run_app.bat` does all of them. By hand, the steps are to train the model with `python -m src.train` and then start the app with `python -m streamlit run app.py`. The model and score files are saved in `models/` and `reports/`. If the model file is missing, the app trains it the first time it opens.

The screens load their fonts and styling from the internet, the same way the design file does, so the app needs an internet connection.

## GitHub checks

The file `.github/workflows/ci.yml` tells GitHub to set up Python, install the packages, train a model, and run the tests when a change is pushed. It does this on Linux and on Windows, with Python 3.10 and 3.13. On Windows it also follows the README's commands and runs `run_app.bat`. GitHub makes a fresh model during the check, so the model file does not need to be stored in the repository.

## If the project is changed later

The app does not check live traffic or weather. To add those, the project would need a traffic or weather service. If a new column is added to the model, update the shared column names, training code, `src/estimate.py`, and tests too.

The screens in `frontend/index.html` must stay the same as the design file. If the design changes, update both, or the design test will fail.
