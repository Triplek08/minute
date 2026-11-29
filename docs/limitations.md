# Limitations and interpretation

- The estimate reflects patterns in a small, supplied dataset of 1,000 orders. It may not generalize to other cities, restaurants, seasons, or courier fleets.
- Distance, traffic, and weather are user-provided inputs. The app does not detect current conditions or calculate a route.
- The target is a point estimate, not a guaranteed delivery window. Test MAE summarizes historical average absolute error; individual predictions may miss by more.
- No item count or food category is supplied. Preparation time is the only kitchen-related feature.
- Missing categories and courier experience are imputed from training data, which reduces information available for those rows.
- A random split evaluates records from the same dataset distribution. It does not establish performance on future dates or entirely new regions.
- Joblib artifacts should only be loaded from trusted sources. Do not deploy an artifact from an unknown party.
- Check dataset and design redistribution rights before making a public GitHub repository. The team should choose and add a license before public release.
