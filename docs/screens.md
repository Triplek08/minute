# How the screens use the model

The app shows the three screens from the Minute design. The screens were made before the model, so they ask for slightly different things than the model needs. This page explains how the two are joined.

## What is the same as the design

Everything you see: the layout, fonts, colours, text, buttons, and the three screens. `frontend/index.html` holds the supplied screens without changes. The test in `tests/test_frontend.py` compares them with `design/Minute_UI_reference.html`.

## What changed

The design file worked out its numbers with fixed sums, and it guessed the distance from the letters in the address. Those parts were removed. Every number now comes from the trained model.

## From the screen to the model

| On the screen | What the model gets |
| --- | --- |
| Pickup and drop-off address | `Distance_km`, the road distance between them |
| Order size: Small, Medium, Large | `Preparation_Time_min`: 9, 13.5, or 20 (the middle of 8-10, 12-15, 18-22) |
| Courier mode: Bike courier, Car courier | `Vehicle_Type`: Bike or Car |
| Time of day: Dinner peak | `Time_of_Day` Evening and `Traffic_Level` High |
| Time of day: Off-peak | `Time_of_Day` Afternoon and `Traffic_Level` Low |
| Weather: Clear, Rain | `Weather`: Clear or Rainy |
| Nothing on the screens | `Courier_Experience_yrs` is left empty |

The screens have no place to enter the courier's experience. The app leaves it empty, and the model fills in the usual value, the same way it handles missing values in the data.

The Estimator screen uses the choices on the Route timeline screen. It starts with a bike courier, dinner peak, and clear weather.

## How the distance is found

The three sample routes already have a distance, so they work straight away.

For typed addresses, the app asks two free OpenStreetMap services. Nominatim finds each address on the map, and OSRM measures the driving route between them. If OSRM cannot be reached, the app uses the straight-line distance multiplied by 1.3. This needs an internet connection, and the typed addresses are sent to those services.

The model was trained on trips from 0.59 km to 19.99 km (about 12.4 miles). Longer trips are refused. Shorter trips use 0.59 km.

## From the model to the screen

- **Delivery window.** The model gives one number, for example 38 minutes. The window is that number plus and minus the model's average error on the test rows (about 6 minutes), so 32-44.
- **Expected arrival.** The time now plus the model's estimate.
- **Kitchen prep.** The range for the order size.
- **Drop-off buffer.** The design's fixed 3 minutes.
- **Courier transit.** What is left of the window after the kitchen and the buffer. The model predicts the whole delivery, so this split is a way of showing the result. The model does not predict each part.
- **The bar.** Shows the share of each of the three parts.
- **Chip numbers.** "Car courier (+1 min)" means the model's estimate is one minute higher with a car than with a bike for this route.

## Messages

When there is no estimate to show, the card shows a dash and one of these messages where the arrival time would be:

| Message | Meaning |
| --- | --- |
| Enter addresses | A pickup or drop-off address is missing |
| Address not found | The map service does not know one of the addresses |
| Over 12.4 mi limit | The trip is longer than any trip in the data |
| Lookup unavailable | The map service could not be reached |

## How the pieces talk

1. `frontend/minute.js` reads the choices and sends them to the app.
2. `app.py` passes them to `src/estimate.py`.
3. `src/estimate.py` builds the model's inputs, finds the distance if needed (`src/geo.py`), and asks the model (`src/predict.py`).
4. The answer goes back to `minute.js`, which writes the numbers into the screens.

The screens are shown with a Streamlit component. This lets Streamlit show the design's own HTML and still run the model in Python.

## Screenshots

![Estimator](screenshots/estimator.png)

![Route timeline](screenshots/route-timeline.png)

![Timing factors](screenshots/timing-factors.png)
