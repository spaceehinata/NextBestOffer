"""Reproducible training entrypoint."""
from src.generate_data import DB_PATH, generate
from src.model import train_model


def main():
    if not DB_PATH.exists():
        details = generate()
        print("Generated synthetic demo database:", details)
    report = train_model()
    print("\nSynthetic test metrics")
    for approach in ("model", "baseline"):
        metrics = report[approach]
        print(f"{approach}: AUC={metrics['roc_auc']:.3f} | AP={metrics['average_precision']:.3f} | NDCG@3={metrics['ndcg_at_3']:.3f} | Hit@3={metrics['hit_rate_at_3']:.3f}")
    print("\nSaved: models/next_best_offer.joblib, reports/metrics.json")


if __name__ == "__main__":
    main()
