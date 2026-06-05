import unittest
from sentiment import analyze_sentiment
from database import get_connection, create_tables

class TestSentiment(unittest.TestCase):

    def test_positive_sentiment(self):
        score, label = analyze_sentiment("I am so happy and excited today!")
        self.assertEqual(label, "positive")

    def test_negative_sentiment(self):
        score, label = analyze_sentiment("I feel terrible and hopeless today")
        self.assertEqual(label, "negative")

    def test_neutral_sentiment(self):
        score, label = analyze_sentiment("Today is a day")
        self.assertEqual(label, "neutral")

    def test_score_range(self):
        score, label = analyze_sentiment("I feel okay")
        self.assertTrue(-1 <= score <= 1)

class TestDatabase(unittest.TestCase):

    def test_connection(self):
        conn = get_connection()
        self.assertIsNotNone(conn)
        conn.close()

    def test_tables_exist(self):
        create_tables()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row['name'] for row in cursor.fetchall()]
        conn.close()
        self.assertIn('users', tables)
        self.assertIn('checkins', tables)
        self.assertIn('alerts', tables)
        self.assertIn('suggestions', tables)
        self.assertIn('community_posts', tables)
        self.assertIn('resources', tables)

if __name__ == '__main__':
    unittest.main()