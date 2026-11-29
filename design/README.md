# Minute UI reference

The source UI direction is the [Minute Figma project](https://www.figma.com/design/ibthh3QTPu2jJVuPc1ihGS/minute-time-estimator?node-id=61102-11407) and the HTML prototype in `Minute_UI_reference.html`. That file holds three screens one after another: Timing factors, Route timeline, and Estimator.

The app shows these screens without changes. `frontend/index.html` contains the same three screens, and `tests/test_frontend.py` fails if they stop matching this file.

The prototype's own script is not used. It guessed route miles from the address text and added fixed minutes. In the app, every number comes from the trained model. See [docs/screens.md](../docs/screens.md).
