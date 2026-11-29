# Why these tools and choices were used

- **Python:** The notebooks and the app use Python.
- **Pandas:** It reads the CSV and lets the code work with the data.
- **scikit-learn:** It is used to prepare the data, train the models, and compare their results.
- **Linear regression:** This is a simple first model to compare against.
- **Random forest:** This gives us another model that can learn more complicated patterns from the data.
- **MAE:** We use this as the main score because it is easy to explain in minutes. We also save RMSE and R-squared.
- **Streamlit:** It makes the form for trying out the model in a browser.
- **Joblib:** It saves the trained model so the app can load it.
- **GitHub Actions:** It runs the training and tests after a code change is pushed.

The app uses the black-and-white style from the Minute design file. It asks for preparation time because there is no order-size column in the dataset. It asks for distance directly because the project does not calculate a route from an address.

## Changes from the earlier files

The cleaning notebook fills missing values before it splits the data. That can let information from the checking rows affect training. The current training code splits first and learns how to fill the missing values from training rows.

The older split CSVs have categories already changed into number columns. The app does not use them, because the columns could be different from the ones the model expects. Instead, the saved model includes the steps to prepare its inputs.

The original Member 7 notebook uses the target name `Delivery_Time`, while the CSV uses `Delivery_Time_min`. It also uses the test results to choose a model. The training script uses the checking rows to choose a model and saves the test rows for the final score.

The HTML design shows an address being changed into an estimated distance. That is only a visual example and does not calculate a real route. The app asks for distance and uses the trained model to make its estimate.
