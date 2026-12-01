import unittest
from fastapi.testclient import TestClient
from api import app


class ApiContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_health_and_overview(self):
        self.assertEqual(self.client.get('/api/health').status_code, 200)
        r = self.client.get('/api/overview')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['report']['customer_count'], 1800)
        self.assertEqual(r.json()['report']['train_events'], 8831)

    def test_customer_scores_come_from_model(self):
        r = self.client.get('/api/customer/C00009?top_k=3&objective=response')
        self.assertEqual(r.status_code, 200)
        recs = r.json()['recommendations']
        self.assertEqual([r['product_id'] for r in recs], ['bill_autopay', 'savings_plan'])
        self.assertAlmostEqual(recs[0]['score'], 0.438869, places=4)

    def test_sql_is_read_only(self):
        good = self.client.post('/api/sql/query',json={'query':'SELECT COUNT(*) AS n FROM customers'})
        self.assertEqual(good.status_code, 200)
        self.assertEqual(good.json()['rows'][0][0], 1800)
        for sql in ('DELETE FROM customers', 'SELECT 1; DELETE FROM offers'):
            self.assertEqual(self.client.post('/api/sql/query',json={'query':sql}).status_code, 400)

    def test_simulator_and_georgian_prompt(self):
        r = self.client.post('/api/experiment',json={'n_per_arm':1800,'baseline_rate':.2,'relative_lift':.1,'seed':25})
        self.assertEqual(r.status_code, 200)
        self.assertIn('two_sided_p_value',r.json())
        self.assertIn('კონტექსტი', self.client.get('/api/prompt?task=compare&lang=ka').json()['prompt'])

if __name__ == '__main__':
    unittest.main()
