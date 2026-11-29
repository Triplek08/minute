"""Column names used by the app and training code."""

TARGET = "Delivery_Time_min"
ID_COLUMNS = ("Order_ID",)
NUMERIC_FEATURES = (
    "Distance_km",
    "Preparation_Time_min",
    "Courier_Experience_yrs",
)
CATEGORICAL_FEATURES = (
    "Weather",
    "Traffic_Level",
    "Time_of_Day",
    "Vehicle_Type",
)
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
REQUIRED_COLUMNS = (TARGET,) + FEATURES

# Shortest and longest delivery distance in the dataset, in kilometres.
# The app does not estimate trips longer than this.
DISTANCE_RANGE_KM = (0.59, 19.99)
