import unittest

from streamlit.testing.v1 import AppTest


class DashboardTests(unittest.TestCase):
    def test_demo_and_language(self):
        app = AppTest.from_file("app.py").run(timeout=20)
        self.assertFalse(app.exception)
        self.assertTrue(app.dataframe)
        app.sidebar.radio[0].set_value("中文").run(timeout=20)
        self.assertFalse(app.exception)
        self.assertEqual(app.title[0].value, "食品需求与浪费规划助手")


if __name__ == "__main__":
    unittest.main()
