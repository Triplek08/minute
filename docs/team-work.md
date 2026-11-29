# Project work notes

These notes show which parts of the project cover the main tasks:

1. **Problem and inputs:** The README and data guide explain what the model predicts and which columns it uses.
2. **Data:** The original CSV is in `data/raw/`. The data guide explains each column.
3. **Exploring the data:** `notebooks/Cleaning_EDA_Split.ipynb` contains the earlier cleaning and data checks. Rerun the notebook if you need new numbers from it.
4. **Cleaning and preparation:** `src/train.py` checks the columns and handles missing values while training.
5. **Models:** The training script compares linear regression and random forest models.
6. **Checking the models:** The script uses a checking split to choose a model and a separate test split for the final score.
7. **App:** `app.py` contains the Streamlit form. `src/predict.py` connects the form to the saved model.
8. **Tests:** The tests check the data, model, and app.

The original Member 7 notebook is saved as `notebooks/Member_7_Dave_original.ipynb`. The newer `notebooks/Member_7_Dave.ipynb` points to the training code used in this project. `src/schema.py` holds the column names used by the app and model.
