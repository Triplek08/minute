# How the model works

## What it predicts

The model uses seven pieces of information about an order and predicts `Delivery_Time_min`. It does not use `Order_ID`, because the ID is just a label for an order.

## Getting the data ready

The training code puts the data-preparation steps and the model together. This is important because the app needs to prepare new orders in the same way as the training data.

For number columns, missing values are filled with the median (the middle value). Number columns are also scaled for linear regression. For text categories such as Weather or Vehicle_Type, missing values are filled with the most common value. The categories are then changed into number columns so the models can use them. If a new category appears in the app, the model can still run.

These steps learn their values from the training rows only. They do not use the held-back test rows.

## How the data is split

The code uses random seed 42 so it can make the same split again. From the 1,000 rows, 200 rows are set aside for the final test. The other 800 rows are split into 640 training rows and 160 checking rows.

Three options are compared: linear regression, a normal random forest, and a random forest with settings chosen by a search. The search tries different numbers of trees and tree sizes. It checks settings using five rounds of cross-validation on the 640 training rows.

The models are compared on the 160 checking rows. The one with the lowest MAE is chosen. It is then trained again using the 640 training rows and the 160 checking rows together. The 200 test rows are used once at the end to report the final result. They are not used to choose the model.

## Scores

- **MAE:** The average size of the prediction error in minutes. This is the main score used to compare models.
- **RMSE:** Also measures prediction error in minutes, but gives larger mistakes more weight.
- **R-squared:** Shows how much of the differences in delivery time the model explains. It can be below zero if the model does a poor job.

The scores are saved to `reports/model_metrics.json`. Check that file after training; scores can change if the data or code changes.

Training also saves `reports/model_comparison.csv`, a table of the three models' scores on the checking rows, and `reports/sample_predictions.csv`, ten example orders with the real delivery time next to each model's prediction.

In the last run, linear regression had the lowest MAE on the checking rows (6.16 minutes, against 7.19 and 7.23 for the two random forests), so it was chosen. On the 200 test rows its MAE was 6.06 minutes, its RMSE was 8.95 minutes, and its R-squared was 0.82.

## Saved model

Training saves the chosen model and its data-preparation steps to `models/delivery_time_model.joblib`. The app loads this file and sends it the seven order details. If the columns, data, or preparation steps change, train the model again.

Each trained model is also saved on its own: `models/linear_regression.joblib`, `models/random_forest.joblib`, and `models/tuned_random_forest.joblib`. These were trained on the 640 training rows.

## Extra columns

Four extra columns made from the original ones were also tried. They did not lower the error on the checking rows, so the model keeps the seven original inputs. The details are in [features.md](features.md).

## Repeating the result

The split, model search, and random forest use the same seed, 42. This makes the run repeatable with the same data and package versions. The score describes this dataset; it does not guarantee the same result in another city or at another time.
