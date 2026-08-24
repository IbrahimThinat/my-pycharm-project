# Retail Sales Dataset — Data Profile

## Source and Collection
This dataset contains point-of-sale transaction records from a small chain of retail
stores. Each row represents a single line item within a transaction — one product
purchased in one visit. The data was exported from the store's POS system and covers
a continuous date range with no known gaps.

## Columns
- Transaction ID: unique identifier for each line item (not the whole basket)
- Customer ID: unique identifier for the customer, repeats across visits
- Category: product category (e.g. Milk Products, Patisserie, Butchers, Beverages)
- Item: specific product name within a category
- Price Per Unit: unit price in USD at time of sale
- Quantity: number of units purchased in that line item
- Total Spent: Price Per Unit multiplied by Quantity
- Payment Method: how the customer paid (Cash, Credit Card, Digital Wallet)
- Location: where the transaction occurred (In-store or Online)
- Transaction Date: date of the transaction

## Known Data Quality Notes
- A small number of rows had missing Quantity values, which were dropped during
  cleaning rather than imputed, since guessing a purchase quantity felt riskier
  than losing a handful of rows.
- Prices are recorded per unit, not per basket, so Total Spent must be computed
  as Price Per Unit times Quantity rather than trusted as an independent field
  in raw exports (the cleaned file already includes it as a derived column).
- The dataset does not include store location beyond "In-store" vs "Online" — no
  city, region, or specific branch information is available.
- Customer demographic data (age, gender, loyalty tier) is not present in this
  export and was never collected at the POS level.

## Intended Use
This dataset was collected to support exploratory analysis of purchasing patterns
across categories, payment preferences, and pricing — not for customer-level
marketing or personalization, since no PII beyond an anonymized Customer ID
is included.