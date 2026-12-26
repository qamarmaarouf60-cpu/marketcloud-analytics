import os
import json

from urllib.request import urlopen
from urllib.parse import urlencode


HDFS_URL = os.getenv(
    "HDFS_URL",
    "http://localhost:9870"
)

YARN_URL = os.getenv(
    "YARN_URL",
    "http://localhost:8088"
)


def read_json(url):

    with urlopen(url, timeout=5) as response:

        return json.loads(
            response.read().decode("utf-8")
        )


def get_hdfs_status():

    query = urlencode({
        "qry": (
            "Hadoop:service=NameNode,"
            "name=FSNamesystemState"
        )
    })

    data = read_json(
        f"{HDFS_URL}/jmx?{query}"
    )

    bean = data["beans"][0]

    return {
        "live_datanodes": bean["NumLiveDataNodes"],
        "dead_datanodes": bean["NumDeadDataNodes"],
        "capacity": bean["CapacityTotal"],
        "used": bean["CapacityUsed"],
        "remaining": bean["CapacityRemaining"]
    }


def get_yarn_status():

    data = read_json(
        f"{YARN_URL}/ws/v1/cluster/metrics"
    )

    metrics = data["clusterMetrics"]

    return {
        "active_nodes": metrics["activeNodes"],
        "lost_nodes": metrics["lostNodes"],
        "applications": metrics["appsSubmitted"],
        "running_apps": metrics["appsRunning"],
        "completed_apps": metrics["appsCompleted"],
        "failed_apps": metrics["appsFailed"],
        "total_memory_mb": metrics["totalMB"],
        "allocated_memory_mb": metrics["allocatedMB"],
        "total_vcores": metrics["totalVirtualCores"]
    }


def get_yarn_nodes():

    data = read_json(
        f"{YARN_URL}/ws/v1/cluster/nodes"
    )

    nodes = data.get("nodes") or {}

    return nodes.get("node") or []


def get_yarn_applications():

    data = read_json(
        f"{YARN_URL}/ws/v1/cluster/apps"
    )

    applications = data.get("apps") or {}

    return applications.get("app") or []


def bytes_to_gb(value):

    return round(value / (1024 ** 3), 2)