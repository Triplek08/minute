# Architecture and setup

## Runtime flow

```mermaid
flowchart LR
  CSV[Raw delivery CSV] --> Train[src.train]
  Train --> Split[Train / validation / test]
  Split --> Pipe[Imputation + scaling / one-hot + regressor]
  Pipe --> Artifact[Joblib model artifact]
  Artifact --> App[Streamlit form]
  App --> Predict[src.predict]
  Predict --> ETA[Estimated minutes + test MAE context]
```

The app and training script share `src/schema.py`, which defines canonical feature names. This prevents the UI from silently passing columns in a different order or using the wrong target. The serialized artifact contains the fitted scikit-learn pipeline and basic model metadata. The pipeline stores its own imputers, encoder, scaler, and estimator, so inference repeats the same transformations used during training.

## Local installation

Install Python 3.10–3.12, create a virtual environment, install `requirements-dev.txt`, and train the model as shown in the root README. Start the UI with `streamlit run app.py`. The first run creates ignored `models/` and `reports/` outputs.

## GitHub workflow

`.github/workflows/ci.yml` checks out the repository, sets up Python 3.12, installs development dependencies, trains a fresh artifact, and runs pytest. The model is generated in CI rather than committed, which keeps the checked-in artifact reproducible from source data and code.

## Extending the app

If address entry or live traffic is added later, it needs an actual geocoding/routing provider and explicit treatment of provider errors and data permissions. A string hash or a fixed traffic assumption must not be presented as a real route estimate. Any new model feature must be added to the shared schema, training data, tests, and UI together.
