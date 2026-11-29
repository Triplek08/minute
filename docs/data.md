# About the data

## Where the data comes from

The original file is `data/raw/Food_Delivery_Times.csv`. It has 1,000 rows. The cleaned version is in `data/processed/`. The older split files are in `data/legacy_splits/`; the app does not use those files.

## Columns

| Column | What it means | How it is used |
| --- | --- | --- |
| `Order_ID` | An order number | Not used by the model |
| `Distance_km` | Delivery distance in kilometres | Number input |
| `Weather` | Weather during delivery | Category input |
| `Traffic_Level` | Traffic level: Low, Medium, or High | Category input |
| `Time_of_Day` | Morning, Afternoon, Evening, or Night | Category input |
| `Vehicle_Type` | Bike, Scooter, or Car | Category input |
| `Preparation_Time_min` | Time spent preparing the order | Number input |
| `Courier_Experience_yrs` | Courier's experience in years | Number input |
| `Delivery_Time_min` | Actual time taken for delivery | Value the model predicts |

Weather values include Clear, Windy, Rainy, Foggy, and Snowy.

## Checks and missing values

The raw file has 1,000 rows and no missing delivery-time values. There are 30 missing values in each of Weather, Traffic_Level, Time_of_Day, and Courier_Experience_yrs. The training code fills missing number values with the median and missing category values with the most common value. It learns these values from training rows only.

The code also checks that the needed columns are present, removes duplicate orders based on the input and delivery-time columns, and rejects delivery times or distances that are zero or below. The order number is removed before training because it does not help predict the time.

The cleaned file has 1,000 rows with no missing values. The raw and cleaned files are different versions of the same orders, so they should not be combined as if they were separate orders.

## Things the data does not tell us

The file does not contain a date, address, map location, restaurant, order size, or live weather and traffic reading. The app cannot use those things. It asks for distance and other conditions directly.

Long delivery times are not removed automatically. Some could be unusual but still real, so they are left in the data unless there is a reason to correct them.
