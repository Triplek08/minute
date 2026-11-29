# Extra columns and which inputs matter most

Run this to repeat everything on this page:

```powershell
python -m src.features
```

It saves the data with the extra columns in `data/processed/engineered_delivery_data.csv`. It also saves two tables in `reports/`: `feature_relevance.csv` and `unusual_delivery_times.csv`.

## Extra columns

Four columns are made from the original ones with Pandas:

| Column | How it is made | Why |
| --- | --- | --- |
| `Traffic_Score` | Low = 1, Medium = 2, High = 3 | Lets traffic be used as a number |
| `Slow_Weather` | 1 for Rainy, Foggy, or Snowy; 0 for Clear or Windy | These three have clearly longer average times |
| `Distance_x_Traffic` | `Distance_km` x `Traffic_Score` | A long trip may lose more time in heavy traffic |
| `Distance_x_Slow_Weather` | `Distance_km` x `Slow_Weather` | A long trip may lose more time in bad weather |

If the traffic or weather is missing for an order, its extra columns are left empty.

## Which inputs matter most

The table shows how much of the differences in delivery time each column explains on its own.

| Column | Explains | Detail |
| --- | --- | --- |
| `Distance_km` | 61.0% | correlation +0.78 |
| `Distance_x_Traffic` (extra) | 48.8% | correlation +0.70 |
| `Distance_x_Slow_Weather` (extra) | 18.6% | correlation +0.43 |
| `Preparation_Time_min` | 9.4% | correlation +0.31 |
| `Weather` | 4.0% | slowest Snowy 67 min, fastest Clear 53 min |
| `Traffic_Level` | 3.8% | slowest High 65 min, fastest Low 53 min |
| `Traffic_Score` (extra) | 3.6% | correlation +0.19 |
| `Slow_Weather` (extra) | 3.2% | correlation +0.18 |
| `Courier_Experience_yrs` | 0.8% | correlation -0.09 |
| `Time_of_Day` | 0.1% | slowest Evening 57 min, fastest Night 55 min |
| `Vehicle_Type` | 0.1% | slowest Car 58 min, fastest Scooter 56 min |

Distance matters most by far. Preparation time is next, then weather and traffic. Courier experience, time of day, and vehicle type make very little difference in this data.

The two columns that multiply by distance score high mainly because distance is inside them.

## Do the extra columns help the model?

Linear regression was trained with and without the extra columns and checked on the validation rows:

| Inputs | Average error (MAE) |
| --- | --- |
| Original seven columns | 6.16 minutes |
| Original and extra columns | 6.22 minutes |

The extra columns do not make the model better. The model already gets the same information from the original columns. So the final model keeps the seven original inputs, and the extra columns are kept as part of the data study.

## Unusual delivery times

Using the 1.5 x IQR rule, 6 of the 1,000 orders have unusually long delivery times: 122, 123, 126, 141, 141, and 153 minutes. No distance, preparation time, or experience value is unusual.

All six are long trips of about 15 to 19 km, so a long delivery is believable. They are kept in the data. Removing them would make the scores look better without making the model better at real deliveries.
