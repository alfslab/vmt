from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]


class ApplicationWorkflowTests(unittest.TestCase):
    def test_clusters_default_to_included_and_analysis_requires_submit(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
        app.button[0].click().run()

        sample = (ROOT / "sample_rvtools.csv").read_bytes()
        app.file_uploader[0].set_value(
            ("sample_rvtools.csv", sample, "text/csv")
        ).run()

        self.assertFalse(app.exception)
        self.assertEqual(app.button[0].label, "🔍 Start analysis")
        self.assertTrue(app.data_editor[0].value["Include"].all())
        self.assertFalse(app.metric)

        app.button[0].click().run()

        self.assertFalse(app.exception)
        self.assertEqual(app.progress[0].value, 100)
        self.assertEqual(app.progress[0].text, "Analysis complete")
        self.assertTrue(any(metric.label == "VMs (Migration)" for metric in app.metric))


if __name__ == "__main__":
    unittest.main()
