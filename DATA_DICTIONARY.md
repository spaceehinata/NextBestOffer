# Data dictionary

**No real customer information.** All rows are generated locally with a fixed random seed (`42`).

## SQLite tables

### customers
`customer_id` (fictional ID), `segment` (simulated business segment), `monthly_income_gel` (fictional monthly income), `avg_balance_gel`, `digital_sessions_30d`, `travel_txn_90d`, `ecommerce_txn_90d`, `monthly_savings_gel`, `risk_band` (fictional risk attribute).

### products
`product_id`, `product_name`, `category`, `description`, `min_income_gel`, `min_balance_gel`, `risk_required`, `margin_index` (arbitrary unitless business value index).

### holdings
`customer_id`, `product_id` (pre-existing product holdings before synthetic exposure events).

### offers
`customer_id`, `product_id`, `event_date`, `accepted` (binary observed offer response). Each customer-product combination is offered at most once. All exposures are sampled from toy eligible products; unexposed candidates have unknown response labels. The event date is generated before or after the global `2026-10-01` holdout cutoff.

## No sensitive data

There are **no names, emails, phone numbers, addresses, account IDs, real transactions, or personal identifiers**. Never paste actual bank customer data into this project or a public repository.

## Analytical notes

Customer behavioral features are deliberately static snapshots across the synthetic simulation for simplicity. In production, they must be point-in-time correct. The synthetic outcome-generating mechanism encodes selected customer/product patterns; observed model accuracy is not evidence for actual banking performance.
