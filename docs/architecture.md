# How the project works

## What happens when you use the app

1. The training script reads the delivery CSV.
2. It cleans a few basic data problems and splits the rows into groups for training, checking, and final testing.
3. It trains and compares a few models.
4. It saves the model that did best on the checking data.
5. The Streamlit app loads that saved model and uses it to estimate delivery time from the details entered on the page.

The main files are:

- `src/schema.py` keeps the column names in one place, so the app and training code use the same names.
- `src/train.py` reads the data, prepares it, trains the models, checks their scores, and saves the result.
- `src/predict.py` loads the saved model and checks the information sent to it.
- `app.py` shows the form and the estimate.

The saved model also includes the steps used to fill in missing values and change category names into numbers. This means the app prepares new orders the same way the training code did.

## Running it on your computer

Use Python 3.10, 3.11, or 3.12. Follow the setup commands in the main README. Run `python -m src.train` once before starting the app. Then run `python -m streamlit run app.py`. The model and score files are saved in `models/` and `reports/`.

## GitHub checks

The file `.github/workflows/ci.yml` tells GitHub to set up Python, install the packages, train a model, and run the tests when a change is pushed. GitHub makes a fresh model during the check, so the model file does not need to be stored in the repository.

## If the project is changed later

The app cannot calculate a route or check live traffic. To add those features, the project would need a map or traffic service. If a new column is added to the model, update the shared column names, training code, app form, and tests too.
