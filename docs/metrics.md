# Metric definitions

Revenue is units multiplied by the selling price after any promotion discount. It is stored per store, product and day in the sales table.

WAPE (weighted absolute percentage error) is the sum of absolute forecast errors divided by the sum of actual values. Lower is better. It is preferred over MAPE because it is stable when some days have very low sales.

Promo lift is the ratio of average daily units on promotion days to average daily units on non-promotion days for the same product and store.

Price-volume-mix splits a revenue change into a volume effect (change in units at the old average price) and a price/mix effect (change in average price at the new units).

Root cause analysis ranks stores, regions, cities, categories and brands by how much their change in revenue deviates from the overall trend.
