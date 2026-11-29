# Test results

## Automated tests

Run them with:

```powershell
python -m pytest -q
```

Last result, on 29 November 2026: **51 passed**. This was checked with Python 3.10, 3.12, 3.13, and 3.14.

| File | Tests | What it checks |
| --- | --- | --- |
| `tests/test_pipeline.py` | 4 | The data loads with the right columns. Missing values and new categories do not break the model. A prediction needs every input and is never below zero. |
| `tests/test_training.py` | 1 | Training saves a model that loads, the scores, every trained model, the comparison table, and the example predictions. |
| `tests/test_estimate.py` | 23 | Screen choices become the right model inputs. The window sits around the estimate and the three parts add up to it. Longer trips and bigger orders take longer. Chip numbers match what switching the chip does. Trips that are too long, missing addresses, and bad values are refused with a clear message. |
| `tests/test_geo.py` | 7 | Addresses are looked up once and remembered. Unknown addresses and network failures are reported. The road distance is used, with the straight-line fallback. These tests do not use the internet. |
| `tests/test_features.py` | 5 | The extra columns are worked out correctly. Distance explains the most. The script saves its files. |
| `tests/test_frontend.py` | 7 | The three screens are the same as the design file. The script only uses fields that exist in the design. |
| `tests/test_app.py` | 2 | The app opens with an estimate from the model and answers a request from the screens. |
| `tests/test_browser.py` | 2 | `streamlit run app.py` starts and serves the page. A real Chrome or Edge browser opens the app, shows an estimate from the model, and gets a higher estimate after choosing a large order. The browser test is skipped if neither browser is installed. |

GitHub Actions runs the same tests after training a fresh model, on Linux and on Windows.

## Checks in the browser

These were done by hand on 29 November 2026 in Chrome, with the app running.

**Does it match the design?** Each screen in the app was measured against the original design file at the same window width. The position, size, font, and colours of every element were compared.

| Screen | Elements compared | Differences at 1440 px wide | Differences at 375 px wide |
| --- | --- | --- | --- |
| Estimator | 112 | Only the numbers from the model | Only the numbers from the model |
| Route timeline | 101 | Only the numbers from the model | Only the numbers from the model |
| Timing factors | 81 | None | None |

**Does it work?**

| Action | Result |
| --- | --- |
| Open the app | The first route shows an estimate from the model (32-44 minutes) |
| Click a sample route | The addresses fill in and the estimate updates |
| Change the order size | The kitchen time and the estimate update |
| Type two real addresses and press Estimate delivery | The road distance is found and the estimate shows |
| Type an address that does not exist | "Address not found" |
| Type two addresses in different cities | "Over 12.4 mi limit" |
| Leave an address empty | "Enter addresses" |
| Swap the addresses | The estimate stays the same for the same distance |
| Reset route | The fields and the result clear |
| Try sample route | The Williamsburg to SoHo route loads |
| Change courier, time of day, or weather | The window moves by the number shown on the chip, on both screens |
| Copy summary | The button shows "Copied" |
| Links between the three screens | Each opens the right screen, and the browser's Back and Forward buttons work |
| Refresh on the Route timeline or Timing factors screen | The same screen opens again |
