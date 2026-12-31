import tempfile
import unittest
from pathlib import Path

import pandas as pd

from analyze_churn import analyze_churn, create_visualizations


class AnalyzeChurnTests(unittest.TestCase):
    def setUp(self):
        self.data = pd.DataFrame(
            {
                "Churn": ["Yes", "No", " yes ", None],
                "Contract": ["Month-to-month", "One year", "Month-to-month", None],
            }
        )

    def test_summary_and_segment_rates(self):
        summary, rates = analyze_churn(self.data)

        self.assertEqual(summary["customers"], 4)
        self.assertEqual(summary["churned"], 2)
        self.assertEqual(summary["retained"], 2)
        self.assertEqual(summary["churn_rate"], 0.5)
        monthly = rates.set_index("segment").loc["Month-to-month"]
        self.assertEqual(monthly["customers"], 2)
        self.assertEqual(monthly["churn_rate"], 1.0)
        self.assertIn("Missing", rates["segment"].tolist())

    def test_rejects_missing_churn_column(self):
        with self.assertRaisesRegex(ValueError, "was not found"):
            analyze_churn(self.data, "Exited")

    def test_rejects_empty_data(self):
        with self.assertRaisesRegex(ValueError, "any customer rows"):
            analyze_churn(self.data.iloc[0:0])

    def test_creates_distribution_and_segment_charts(self):
        summary, rates = analyze_churn(self.data)
        with tempfile.TemporaryDirectory() as output_dir:
            create_visualizations(summary, rates, output_dir)
            self.assertTrue(Path(output_dir, "churn_distribution.png").is_file())
            self.assertTrue(Path(output_dir, "churn_by_segment.png").is_file())


if __name__ == "__main__":
    unittest.main()
