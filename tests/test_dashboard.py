import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

from dashboard.utils.data_loader import (
    load_data,
    calculate_kpis,
    format_mad
)

from dashboard.utils.cluster_monitor import (
    get_hdfs_status,
    get_yarn_status,
    get_yarn_nodes,
    get_yarn_applications,
    bytes_to_gb
)


class TestDashboard(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()

        self.folder = Path(self.temp.name)

        files = {
            "revenue_by_city.tsv":
                "Casablanca\t500.00\n"
                "Rabat\t50.00\n",

            "sales_by_product.tsv":
                "Smartphone\t5\t500.00\n"
                "Tablette\t1\t50.00\n",

            "monthly_sales.tsv":
                "2026-01\t3\t250.00\n"
                "2026-02\t3\t300.00\n",

            "campaign_performance.tsv":
                "Ramadan\t2\t5\t500.00\n"
                "Sans campagne\t1\t1\t50.00\n"
        }

        for filename, content in files.items():

            (self.folder / filename).write_text(
                content,
                encoding="utf-8"
            )

    def tearDown(self):

        self.temp.cleanup()

    def test_load_cities(self):

        df = load_data(
            "revenue_by_city",
            self.folder
        )

        self.assertEqual(len(df), 2)

        self.assertEqual(
            df["revenue"].sum(),
            550
        )

    def test_load_products(self):

        df = load_data(
            "sales_by_product",
            self.folder
        )

        self.assertEqual(
            df["quantity"].sum(),
            6
        )

        self.assertEqual(
            df["revenue"].sum(),
            550
        )

    def test_load_monthly_sales(self):

        df = load_data(
            "monthly_sales",
            self.folder
        )

        self.assertEqual(len(df), 2)

        self.assertEqual(
            df["revenue"].sum(),
            550
        )

    def test_campaigns_and_kpis(self):

        df = load_data(
            "campaign_performance",
            self.folder
        )

        kpis = calculate_kpis(df)

        self.assertEqual(
            kpis["transactions"],
            3
        )

        self.assertEqual(
            kpis["quantity"],
            6
        )

        self.assertEqual(
            kpis["revenue"],
            550
        )

        self.assertAlmostEqual(
            kpis["average_basket"],
            550 / 3
        )

    def test_missing_file(self):

        (
            self.folder / "revenue_by_city.tsv"
        ).unlink()

        with self.assertRaises(FileNotFoundError):

            load_data(
                "revenue_by_city",
                self.folder
            )

    def test_invalid_format(self):

        (
            self.folder / "revenue_by_city.tsv"
        ).write_text(
            "Casablanca\tabc\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):

            load_data(
                "revenue_by_city",
                self.folder
            )

    def test_format_mad(self):

        self.assertEqual(
            format_mad(1500.50),
            "1 500,50 MAD"
        )

    def test_bytes_conversion(self):

        self.assertEqual(
            bytes_to_gb(1024 ** 3),
            1.0
        )

    @patch("dashboard.utils.cluster_monitor.read_json")
    def test_hdfs_status(self, mock_json):

        mock_json.return_value = {
            "beans": [{
                "NumLiveDataNodes": 2,
                "NumDeadDataNodes": 0,
                "CapacityTotal": 100000,
                "CapacityUsed": 1000,
                "CapacityRemaining": 99000
            }]
        }

        status = get_hdfs_status()

        self.assertEqual(
            status["live_datanodes"],
            2
        )

        self.assertEqual(
            status["dead_datanodes"],
            0
        )

    @patch("dashboard.utils.cluster_monitor.read_json")
    def test_yarn_status(self, mock_json):

        mock_json.return_value = {
            "clusterMetrics": {
                "activeNodes": 2,
                "lostNodes": 0,
                "appsSubmitted": 4,
                "appsRunning": 0,
                "appsCompleted": 4,
                "appsFailed": 0,
                "totalMB": 3072,
                "allocatedMB": 0,
                "totalVirtualCores": 4
            }
        }

        status = get_yarn_status()

        self.assertEqual(
            status["active_nodes"],
            2
        )

        self.assertEqual(
            status["completed_apps"],
            4
        )

    @patch("dashboard.utils.cluster_monitor.read_json")
    def test_yarn_nodes(self, mock_json):

        mock_json.return_value = {
            "nodes": {
                "node": [
                    {
                        "nodeHostName": "worker1",
                        "state": "RUNNING"
                    },
                    {
                        "nodeHostName": "worker2",
                        "state": "RUNNING"
                    }
                ]
            }
        }

        self.assertEqual(
            len(get_yarn_nodes()),
            2
        )

    @patch("dashboard.utils.cluster_monitor.read_json")
    def test_yarn_applications(self, mock_json):

        mock_json.return_value = {
            "apps": {
                "app": [{
                    "name": "revenue_by_city",
                    "state": "FINISHED",
                    "finalStatus": "SUCCEEDED"
                }]
            }
        }

        applications = get_yarn_applications()

        self.assertEqual(
            applications[0]["finalStatus"],
            "SUCCEEDED"
        )


if __name__ == "__main__":

    unittest.main()