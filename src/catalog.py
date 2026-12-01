"""Synthetic product catalog and simplified demonstration-only rules."""

PRODUCTS = [
    ("savings_plan", "Smart Savings Plan", "Savings", "Automated monthly saving goal", 0, 0, 0, 1.1),
    ("round_up", "Round-up Savings", "Savings", "Save spare change from purchases", 0, 0, 0, 0.7),
    ("term_deposit", "Term Deposit", "Savings", "A fixed-term savings option", 0, 1000, 0, 1.5),
    ("cashback_card", "Everyday Cashback Card", "Cards", "Reward eligible everyday purchases", 900, 0, 0, 1.6),
    ("travel_card", "Travel Benefits Card", "Cards", "Travel-oriented card rewards", 1200, 0, 0, 1.8),
    ("bill_autopay", "Bill AutoPay", "Digital", "Simplify recurring bill payments", 0, 0, 0, 0.8),
    ("budget_coach", "Budget Insights", "Digital", "Personal cash-flow and budget insights", 0, 0, 0, 0.9),
    ("premium_bundle", "Premium Digital Bundle", "Digital", "Enhanced features and support", 2500, 0, 0, 2.0),
    ("installment", "Installment Payments", "Lending", "Split eligible purchases into installments", 1500, 0, 1, 1.9),
    ("personal_loan", "Personal Loan", "Lending", "A personal financing product", 1800, 0, 1, 2.2),
    ("family_bundle", "Family Banking Bundle", "Services", "Shared household money-management tools", 1000, 0, 0, 1.2),
]
PRODUCT_COLUMNS = ["product_id", "product_name", "category", "description", "min_income_gel", "min_balance_gel", "risk_required", "margin_index"]
SEGMENTS = ["Student", "Young Professional", "Family", "Established", "Retiree"]


def is_eligible(customer, product):
    """Illustrative filtering; never use as real credit eligibility policy."""
    return (
        float(customer["monthly_income_gel"]) >= float(product["min_income_gel"])
        and float(customer["avg_balance_gel"]) >= float(product["min_balance_gel"])
        and (not int(product["risk_required"]) or customer["risk_band"] != "high")
    )
