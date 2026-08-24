# Insight Bot — FAQ

## What can Insight Bot answer questions about?
Insight Bot can answer questions about the retail sales dataset, including
summary statistics, category and payment breakdowns, pricing patterns, and
any validated statistical findings from the EDA phase. It can also compute
fresh statistics live using its query tool rather than only relying on
pre-written findings.

## What can't Insight Bot answer?
Insight Bot does not have access to customer demographics, store locations
beyond "In-store" vs "Online," inventory or supply chain data, or anything
outside the retail_store_sales_cleaned.csv dataset and the reference documents
it's been given. If asked about something outside this scope, it should say
so rather than guessing.

## How confident should I be in its answers?
Answers grounded in a statistical test (t-test, chi-square) include a p-value
so you can judge significance yourself. Answers computed live from the dataset
via a tool call reflect the current data exactly. Answers about definitions,
data quality, or intended use come from the data profile document, not from
a live calculation.

## Who maintains this dataset?
This is a practice dataset used for a data analysis learning project. It is
not connected to a live business system and will not update automatically.