import unittest
import pandas as pd
from streamlit.testing.v1 import AppTest
from logic.detection import detect_campaign_anomaly, detect_creative_fatigue
from logic.scoring import calculate_campaign_scores, calculate_creative_scores


class LogicTests(unittest.TestCase):
    def test_demo_and_campaign_boundary(self):
        rows = pd.read_csv('data/campaigns.csv').set_index('campaign_name')
        self.assertFalse(detect_campaign_anomaly(rows.loc['Borderline Search']))
        row = rows.loc['Borderline Search'].copy()
        row['current_cpl'] = 125
        self.assertTrue(detect_campaign_anomaly(row))
        row['current_conversions'] = 2
        self.assertFalse(detect_campaign_anomaly(row))
        row['current_conversions'], row['current_spend'] = 3, 149
        self.assertFalse(detect_campaign_anomaly(row))
        self.assertEqual(calculate_campaign_scores(rows.loc['Enterprise Leads']),
                         {'severity': 71.8, 'impact': 87.5, 'confidence': 100.0, 'priority': 84.5, 'excess_spend': 1050})

    def test_creative_detection_and_scores(self):
        rows = pd.read_csv('data/creatives.csv').set_index('creative_name')
        self.assertEqual([name for name, row in rows.iterrows() if detect_creative_fatigue(row)], ['Video A', 'Video C'])
        self.assertEqual(calculate_creative_scores(rows.loc['Video A']),
                         {'severity': 80.0, 'impact': 40.9, 'confidence': 100.0, 'priority': 66.4, 'excess_spend': 450})
        row = rows.loc['Video A'].copy()
        row['impressions'] = 4999
        self.assertFalse(detect_creative_fatigue(row))
        row['impressions'], row['frequency'] = 5000, 2.9
        self.assertFalse(detect_creative_fatigue(row))


class AppTests(unittest.TestCase):
    def test_approve_dismiss_and_task_list(self):
        app = AppTest.from_file('../app.py').run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.session_state['tasks']), 0)
        approve = next(b for b in app.button if b.label == 'Approve & add to tasks')
        approved_id = approve.key.removeprefix('approve-')
        approve.click().run()
        self.assertEqual(len(app.session_state['tasks']), 1)
        self.assertTrue(any(b.label == '✓ Added to tasks' and b.disabled for b in app.button))
        self.assertEqual(len(app.dataframe), 1)
        next(b for b in app.button if b.key == 'dismiss-' + approved_id).click().run()
        self.assertEqual(len(app.session_state['tasks']), 1)
        self.assertIn(approved_id, app.session_state['dismissed'])
        self.assertFalse(any(b.key == 'dismiss-' + approved_id for b in app.button))
        self.assertEqual(len(app.dataframe), 1)
        other = next(b for b in app.button if b.label == 'Dismiss')
        other.click().run()
        self.assertEqual(len(app.session_state['tasks']), 1)
        self.assertEqual(len(app.session_state['dismissed']), 2)
        self.assertFalse(app.exception)


if __name__ == '__main__':
    unittest.main()
