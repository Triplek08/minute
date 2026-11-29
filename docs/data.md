# Data dictionary and quality

## Source

`data/raw/Food_Delivery_Times.csv` is the supplied 1,000-row dataset. The project retains the source file unchanged. The cleaning notebook's output is kept in `data/processed/`; pre-encoded split files are kept in `data/legacy_splits/` for provenance and are not used in app inference.

| Column | Meaning | Model role | Notes |
| --- | --- | --- | --- |
| `Order_ID` | Order identifier | Excluded | Identifier only; not a predictive input. |
| `Distance_km` | Delivery distance in kilometres | Numeric feature | Must be positive. |
| `Weather` | Weather category | Categorical feature | Supplied categories include Clear, Windy, Rainy, Foggy, Snowy; missing values are imputed. |
| `Traffic_Level` | Traffic category | Categorical feature | Low, Medium, High; missing values are imputed. |
| `Time_of_Day` | Broad time period | Categorical feature | Morning, Afternoon, Evening, Night; missing values are imputed. |
| `Vehicle_Type` | Courier vehicle class | Categorical feature | Bike, Scooter, Car. |
| `Preparation_Time_min` | Order preparation time in minutes | Numeric feature | Used as observed; not inferred from order size. |
| `Courier_Experience_yrs` | Courier experience in years | Numeric feature | Missing values are median-imputed. |
| `Delivery_Time_min` | Observed delivery duration in minutes | Target | Must be positive and numeric. |

## Observed quality checks

The raw dataset has 1,000 rows, no duplicate rows when comparing the feature/target values without `Order_ID`, no missing target, and 30 missing values each in `Weather`, `Traffic_Level`, `Time_of_Day`, and `Courier_Experience_yrs` (3% of rows per field). The supplied cleaned file has 1,000 rows and no missing fields. Raw and cleaned records are not treated as additional independent observations.

The training loader drops `Order_ID`, rejects absent required columns, drops rows whose target cannot be parsed, rejects non-positive target/distance values, and removes duplicate rows based on predictors plus target. Missing predictor values remain for the pipeline's train-fitted imputers.

## Outliers and data limits

The project does not remove long delivery times as outliers by default: unusually long deliveries may be valid and matter to evaluation. Validate the source before changing this policy. The dataset has no timestamps, coordinates, order-item counts, restaurant identifiers, or live traffic readings. The model cannot estimate route distance from addresses or explain kitchen time by item volume.
