# What to keep in mind

- The model was trained on 1,000 delivery records. Other cities, restaurants, seasons, or courier groups may have different patterns.
- The app does not check live traffic or weather. It uses the time of day and weather chosen on the Route timeline screen.
- The screens offer two choices each for courier, time of day, and weather. The model also knows scooters, medium traffic, morning and night, and foggy, snowy, and windy weather, but the design has no buttons for them.
- The screens do not ask for courier experience, so the estimate is for a courier with the usual experience.
- The result is one estimate, not a promise of when the order will arrive. The window is the estimate plus and minus the average error on the test rows; one delivery can be off by more.
- The split into kitchen, trip, and handoff minutes is a way of showing the result. The model predicts the whole delivery time.
- The text and figures on the Timing factors screen come from the design. They are not worked out by the model.
- The dataset has no item count or food type. Each order size uses a fixed preparation time.
- Typed addresses need an internet connection and are sent to OpenStreetMap services to find the distance. If the address is unclear, the map may find a different place with the same name. The sample routes do not need a lookup.
- Trips longer than 19.99 km (about 12.4 miles) are refused, because the data has no longer trips.
- The screens load their fonts and styling from the internet, so the app needs a connection to look right.
- Some rows are missing information. The model fills in those values, but that means it has less detail for those orders.
- The test rows come from the same dataset. This does not show how the model will do on future deliveries or in a new area.
- Only load a saved model from a source you trust.
- Check that you have permission to share the dataset and design before using them in another project. No software license has been added here.
