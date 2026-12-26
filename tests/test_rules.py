
import unittest

from backend.app.analysis.rules import analyze_cluster_evidence


class TestIncidentRules(unittest.TestCase):

    def test_crash_loop_detection(self):
        data = {
            "pods": [{
                "pod_name": "checkout",
                "namespace": "default",
                "ready": False,
                "containers": [{
                    "container_name": "server",
                    "restart_count": 8,
                    "reason": "CrashLoopBackOff",
                    "message": "Container repeatedly restarted",
                }],
            }]
        }

        findings = analyze_cluster_evidence(data)

        rule_ids = [finding["rule_id"] for finding in findings]
        self.assertIn("K8S-001", rule_ids)

    def test_unhealthy_node_detection(self):
        data = {
            "nodes": [{
                "node_name": "worker-1",
                "ready": False,
                "memory_pressure": False,
                "disk_pressure": False,
                "pid_pressure": False,
            }]
        }

        findings = analyze_cluster_evidence(data)

        self.assertTrue(
            any(f["rule_id"] == "K8S-004" for f in findings)
        )

    def test_healthy_cluster(self):
        data = {
            "pods": [{
                "pod_name": "frontend",
                "namespace": "default",
                "phase": "Running",
                "ready": True,
                "restart_count": 0,
                "containers": [{
                    "container_name": "server",
                    "ready": True,
                    "restart_count": 0,
                    "state": "running",
                    "reason": None,
                    "message": None,
                }],
            }],
            "nodes": [{
                "node_name": "worker-1",
                "ready": True,
                "memory_pressure": False,
                "disk_pressure": False,
                "pid_pressure": False,
            }],
            "events": [],
        }

        findings = analyze_cluster_evidence(data)

        self.assertEqual(findings, [])


    def test_healthy_pod_with_historical_restarts(self):
        data = {
            "pods": [{
                "pod_name": "frontend",
                "namespace": "default",
                "ready": True,
                "containers": [{
                    "container_name": "server",
                    "restart_count": 36,
                    "reason": None,
                }],
            }]
        }

        findings = analyze_cluster_evidence(data)

        self.assertNotIn(
            "K8S-003",
            [finding["rule_id"] for finding in findings],
        )

    def test_unhealthy_pod_with_high_restarts(self):
        data = {
            "pods": [{
                "pod_name": "checkout",
                "namespace": "default",
                "ready": False,
                "containers": [{
                    "container_name": "server",
                    "restart_count": 8,
                    "reason": None,
                }],
            }]
        }

        findings = analyze_cluster_evidence(data)

        self.assertIn(
            "K8S-003",
            [finding["rule_id"] for finding in findings],
        )

if __name__ == "__main__":
    unittest.main()
