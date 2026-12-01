"""Checks for synthetic data integrity used before training."""
from .model import load_tables
from .catalog import is_eligible


def audit(db_path=None):
    customers, products, offers, holdings = load_tables(db_path) if db_path else load_tables()
    checks = {
        "customers_not_empty": len(customers) > 0,
        "offers_not_empty": len(offers) > 0,
        "unique_customers": not customers["customer_id"].duplicated().any(),
        "unique_products": not products["product_id"].duplicated().any(),
        "unique_offer_pairs": not offers.duplicated(["customer_id", "product_id"]).any(),
        "known_customers_in_offers": offers["customer_id"].isin(customers["customer_id"]).all(),
        "known_products_in_offers": offers["product_id"].isin(products["product_id"]).all(),
        "binary_acceptance": offers["accepted"].isin([0, 1]).all(),
        "no_null_offer_fields": not offers.isnull().any().any(),
    }
    return checks


if __name__ == "__main__":
    results = audit()
    for name, passed in results.items():
        print(("PASS" if passed else "FAIL") + ": " + name)
    if not all(results.values()):
        raise SystemExit("Data quality checks did not pass")
