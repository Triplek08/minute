# What to keep in mind

- The model was trained on 1,000 delivery records. Other cities, restaurants, seasons, or courier groups may have different patterns.
- The app uses the distance, weather, and traffic that a person enters. It does not check live conditions or find a route.
- The result is one estimate, not a promise of when the order will arrive. The MAE score is the average error on the test rows; one delivery can be off by more.
- The dataset has no item count or food type. Preparation time is the only information about the kitchen.
- Some rows are missing information. The model fills in those values, but that means it has less detail for those orders.
- The test rows come from the same dataset. This does not show how the model will do on future deliveries or in a new area.
- Only load a saved model from a source you trust.
- Check that you have permission to share the dataset and design before using them in another project. No software license has been added here.
