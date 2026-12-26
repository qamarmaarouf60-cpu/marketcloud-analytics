import pandas as pd
import streamlit as st
import plotly.express as px

from utils.data_loader import (
    setup_page,
    RESULTS_DIR
)

from utils.cluster_monitor import (
    get_hdfs_status,
    get_yarn_status,
    get_yarn_nodes,
    get_yarn_applications,
    bytes_to_gb
)


setup_page("Supervision du cluster Hadoop")

st.button("Actualiser les informations")

st.subheader("Architecture du cluster")

col1, col2, col3 = st.columns(3)

with col1:

    st.info(
        "Master\n\n"
        "NameNode\n\n"
        "ResourceManager"
    )

with col2:

    st.info(
        "Worker 1\n\n"
        "DataNode\n\n"
        "NodeManager"
    )

with col3:

    st.info(
        "Worker 2\n\n"
        "DataNode\n\n"
        "NodeManager"
    )

st.divider()

st.subheader("Stockage distribué HDFS")

try:

    hdfs = get_hdfs_status()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "DataNodes actifs",
        hdfs["live_datanodes"]
    )

    col2.metric(
        "DataNodes en panne",
        hdfs["dead_datanodes"]
    )

    col3.metric(
        "Stockage HDFS utilisé",
        f'{bytes_to_gb(hdfs["used"])} Gio'
    )

    if (
        hdfs["live_datanodes"] == 2
        and hdfs["dead_datanodes"] == 0
    ):

        st.success("Les deux DataNodes sont actifs.")

    else:

        st.warning("Le cluster HDFS fonctionne en mode dégradé.")

    if hdfs["capacity"] > 0:

        ratio = hdfs["used"] / hdfs["capacity"]

        st.progress(
            max(0.0, min(1.0, ratio))
        )

    st.caption(
        "Les capacités HDFS sont rapportées par Hadoop. "
        "Les conteneurs partagent le même stockage physique."
    )

except (OSError, ValueError, KeyError, IndexError, TypeError) as error:

    st.error(f"Connexion HDFS indisponible : {error}")

st.divider()

st.subheader("Gestion des ressources YARN")

try:

    yarn = get_yarn_status()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "NodeManagers actifs",
        yarn["active_nodes"]
    )

    col2.metric(
        "Applications terminées",
        yarn["completed_apps"]
    )

    col3.metric(
        "Applications en cours",
        yarn["running_apps"]
    )

    col4.metric(
        "Applications échouées",
        yarn["failed_apps"]
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Mémoire YARN disponible au total",
        f'{yarn["total_memory_mb"]} Mo'
    )

    col2.metric(
        "Cœurs virtuels YARN",
        yarn["total_vcores"]
    )

    if yarn["total_memory_mb"] > 0:

        ratio = (
            yarn["allocated_memory_mb"]
            / yarn["total_memory_mb"]
        )

        st.progress(max(0.0, min(1.0, ratio)))

        st.caption("Utilisation de la mémoire YARN")

except (OSError, ValueError, KeyError, IndexError, TypeError) as error:

    st.error(f"Connexion YARN indisponible : {error}")

st.divider()

st.subheader("État des Workers")

try:

    nodes = get_yarn_nodes()

    if nodes:

        df = pd.DataFrame(nodes)

        columns = [
            "nodeHostName",
            "state",
            "numContainers",
            "usedMemoryMB",
            "availMemoryMB"
        ]

        available = [
            column for column in columns
            if column in df.columns
        ]

        st.dataframe(
            df[available] if available else df,
            hide_index=True
        )

    else:

        st.info("Aucun NodeManager disponible.")

except (OSError, ValueError, KeyError, TypeError) as error:

    st.error(str(error))

st.divider()

st.subheader("Historique des applications MapReduce")

try:

    applications = get_yarn_applications()

    if applications:

        df = pd.DataFrame(applications)

        columns = [
            "id",
            "name",
            "applicationType",
            "state",
            "finalStatus",
            "progress"
        ]

        available = [
            column for column in columns
            if column in df.columns
        ]

        st.dataframe(
            df[available] if available else df,
            hide_index=True
        )

    else:

        st.info("Aucune application disponible.")

except (OSError, ValueError, KeyError, TypeError) as error:

    st.error(str(error))

st.divider()

st.subheader("Benchmark des performances")

benchmark_path = RESULTS_DIR / "benchmark.csv"

if benchmark_path.is_file():

    try:

        benchmark = pd.read_csv(benchmark_path)

        benchmark["transactions"] = (
            benchmark["transactions"].astype(str)
        )

        fig = px.bar(
            benchmark,
            x="transactions",
            y=[
                "local_time_seconds",
                "hadoop_time_seconds"
            ],
            barmode="group",
            title="Python local vs Hadoop distribué",
            labels={
                "transactions": "Transactions",
                "value": "Durée (secondes)",
                "variable": "Méthode"
            }
        )

        st.plotly_chart(fig)

        st.dataframe(
            benchmark,
            hide_index=True
        )

    except (OSError, ValueError, KeyError) as error:

        st.error(f"Benchmark invalide : {error}")

else:

    st.info(
        "Le benchmark sera affiché lorsque "
        "results/benchmark.csv sera disponible."
    )

st.divider()

st.subheader("Interfaces Hadoop")

col1, col2 = st.columns(2)

with col1:

    st.link_button(
        "Interface HDFS",
        "http://localhost:9870"
    )

with col2:

    st.link_button(
        "Interface YARN",
        "http://localhost:8088"
    )