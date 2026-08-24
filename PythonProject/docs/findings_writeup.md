# EDA Findings Write-Up

## Summary
Exploratory analysis of the retail sales dataset surfaced a handful of patterns
worth flagging for anyone building on top of this data.

## Pricing
Item_6_FOOD stands out as unusually cheap relative to the rest of the catalog —
its average Price Per Unit is roughly 47% below the overall average, and this
difference held up under a t-test (p < 0.001), so it isn't just noise from a
small sample. Anyone using average price as a proxy for product tier should be
aware this single item will pull category averages down if it's not excluded
or handled separately.

## Payment Method and Category
We tested whether customers pay differently depending on what they buy —
for example, whether people paying cash tend to buy cheaper categories. A
chi-square test between Category and Payment Method came back with no
significant relationship (p = 0.773). In plain terms: payment method choice
looks essentially independent of what's being purchased in this dataset.

## Correlations
Total Spent is, unsurprisingly, driven by both Price Per Unit (moderate
correlation, ~0.63) and Quantity (somewhat stronger, ~0.71). Price and
Quantity themselves are essentially uncorrelated with each other (~0.01),
meaning customers aren't systematically buying fewer units when prices are
higher, at least not within this dataset.

## Caveats
These findings describe patterns in this specific dataset and time range only.
No causal claims are being made — the chi-square and correlation results
describe association, not why those associations exist.