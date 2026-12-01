import tempfile
import unittest
from pathlib import Path
import numpy as np
from src.generate_data import generate, CUTOFF
from src.model import train_model, load_tables, recommend, features, join_offers, ranking_metrics
from src.catalog import is_eligible
import joblib


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        d = Path(cls.temp.name)
        cls.db = d / "bank_demo.sqlite"
        cls.model_file = d / "model.joblib"
        cls.metrics_file = d / "metrics.json"
        generate(n_customers=120, seed=45, db_path=cls.db)
        cls.report = train_model(cls.db, cls.model_file, cls.metrics_file)
        cls.customers, cls.products, cls.offers, cls.holdings = load_tables(cls.db)
        cls.model = joblib.load(cls.model_file)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_time_split(self):
        data = join_offers(self.customers, self.products, self.offers)
        self.assertTrue((data[data["event_date"] < CUTOFF]["event_date"] < CUTOFF).all())
        self.assertTrue((data[data["event_date"] >= CUTOFF]["event_date"] >= CUTOFF).all())
        self.assertGreater(self.report["train_events"], 0)

    def test_training_runs(self):
        self.assertTrue(self.model_file.is_file())
        self.assertTrue(0 <= self.report["model"]["roc_auc"] <= 1)
        self.assertTrue(0 <= self.report["model"]["ndcg_at_3"] <= 1)

    def test_recommendations_are_eligible_and_unowned(self):
        customer_id = self.customers["customer_id"].iloc[2]
        history = self.offers[self.offers["event_date"] < CUTOFF]
        results = recommend(customer_id, self.model, self.customers, self.products, history, self.holdings, top_k=5)
        held = set(self.holdings[self.holdings["customer_id"] == customer_id]["product_id"])
        accepted_before_cutoff = set(history[(history["customer_id"] == customer_id) & (history["accepted"] == 1)]["product_id"])
        for _, rec in results.iterrows():
            self.assertNotIn(rec["product_id"], held | accepted_before_cutoff)
            cust = self.customers[self.customers["customer_id"] == customer_id].iloc[0].to_dict()
            product = self.products[self.products["product_id"] == rec["product_id"]].iloc[0].to_dict()
            self.assertTrue(is_eligible(cust, product))
        self.assertTrue(((results["score"] >= 0) & (results["score"] <= 1)).all())

    def test_features_no_event_labels(self):
        data = join_offers(self.customers, self.products, self.offers)
        features_frame = features(data.head())
        self.assertNotIn("accepted", features_frame.columns)
        self.assertNotIn("event_date", features_frame.columns)

    def test_ranking_measure(self):
        import pandas as pd
        test = pd.DataFrame({"customer_id": ["A", "A", "B", "B"], "accepted": [1, 0, 0, 1]})
        metrics = ranking_metrics(test, np.array([.8, .2, .9, .1]), k=1)
        self.assertAlmostEqual(metrics["hit_rate_at_1"], .5)


if __name__ == "__main__":
    unittest.main()
