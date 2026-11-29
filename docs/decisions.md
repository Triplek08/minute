# Why these tools and choices were used

- **Python:** The notebooks and the app use Python.
- **Pandas:** It reads the CSV and lets the code work with the data.
- **scikit-learn:** It is used to prepare the data, train the models, and compare their results.
- **Linear regression:** This is a simple first model to compare against.
- **Random forest:** This gives us another model that can learn more complicated patterns from the data.
- **MAE:** We use this as the main score because it is easy to explain in minutes. We also save RMSE and R-squared.
- **Streamlit:** It runs the app in a browser and runs the model in Python.
- **Joblib:** It saves the trained model so the app can load it.
- **GitHub Actions:** It runs the training and tests after a code change is pushed.
- **OpenStreetMap services:** They find the road distance between two typed addresses for free and without an account.

## Showing the design exactly

The app had to look exactly like the Minute design. Streamlit's own buttons and inputs cannot be styled to match it closely enough. So the app shows the design's own HTML inside a Streamlit component, and Streamlit still loads the model and makes every estimate. The screens and the model talk through that component.

The design asks for addresses and an order size. The data has a distance and a preparation time. The app joins them like this:

- **Addresses:** The design file guessed a distance from the letters in the address. That is not a real distance, so it was removed. The app now finds the road distance between the two addresses.
- **Order size:** The data has no order size. Each size uses the preparation time shown for it on the Timing factors screen.
- **Courier experience:** The screens do not ask for it. It is left empty and the model fills in the usual value.
- **Delivery window:** The model gives one number. The window is that number plus and minus the model's average error on the test rows.

## Changes from the earlier files

The cleaning notebook splits the data first and then fills missing values using the training rows only, which is the right order. It saves split CSVs with the categories already changed into number columns. The app does not use those files, because the columns could be different from the ones the model expects. Instead, the saved model includes the steps to prepare its inputs.

The original Member 7 notebook uses the target name `Delivery_Time`, while the CSV uses `Delivery_Time_min`. It also uses the test results to choose a model. The training script uses the checking rows to choose a model and saves the test rows for the final score.

An earlier version of the app was a plain Streamlit form that asked for the distance and other details directly. It worked, but it did not look like the design, so it was replaced.
