import unittest

from backend.app.analysis.rca import (
    correlate_findings,
    identify_probable_cause,
    perform_root_cause_analysis,
)


class TestRootCauseAnalysis(unittest.TestCase):

    def setUp(self):
        self.findings = [
            {
                "rule_id": "K8S-001",
                "resource_type": "Pod",
                "resource_name": "payment-service",
                "namespace": "default",
                "evidence": {
                    "container": "payment-container",
                    "restart_count": 8,
                },
            },
            {
                "rule_id": "K8S-002",
                "resource_type": "Pod",
                "resource_name": "payment-service",
                "namespace": "default",
                "evidence": {},
            },
        ]

    def test_findings_are_grouped(self):
        groups = correlate_findings(self.findings)

        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0]["findings"]), 2)

    def test_probable_cause_is_identified(self):
        groups = correlate_findings(self.findings)

        result = identify_probable_cause(groups[0])

        self.assertIn("crash", result["probable_cause"].lower())
        self.assertFalse(result["confirmed"])
        self.assertIsNone(result["confidence_score"])

    def test_insufficient_evidence(self):
        result = perform_root_cause_analysis([])

        self.assertEqual(result["root_cause_count"], 0)
        self.assertEqual(result["root_causes"], [])

    def test_complete_rca_result(self):
        result = perform_root_cause_analysis(self.findings)

        self.assertEqual(result["root_cause_count"], 1)
        self.assertEqual(
            result["analysis_type"],
            "deterministic",
        )


if __name__ == "__main__":
    unittest.main()
