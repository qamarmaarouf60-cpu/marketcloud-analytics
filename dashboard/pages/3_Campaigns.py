import streamlit as st
import plotly.express as px

from utils.data_loader import (
    setup_page,
    load_or_stop,
    format_number,
    format_mad,
    calculate_kpis,
    download_data
)


setup_page("Campagnes marketing")

campaigns = load_or_stop("campaign_performance")

selected = st.multiselect(
    "Sélectionner les campagnes",
    options=campaigns["campaign"].tolist(),
    default=campaigns["campaign"].tolist()
)

filtered = campaigns[
    campaigns["campaign"].isin(selected)
].copy()

if filtered.empty:

    st.warning("Sélectionnez au moins une campagne.")

    st.stop()

kpis = calculate_kpis(filtered)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Transactions",
    format_number(kpis["transactions"])
)

col2.metric(
    "Articles vendus",
    format_number(kpis["quantity"])
)

col3.metric(
    "Chiffre d'affaires",
    format_mad(kpis["revenue"])
)

st.divider()

left, right = st.columns(2)

with left:

    fig = px.bar(
        filtered,
        x="campaign",
        y="revenue",
        color="campaign",
        title="Chiffre d'affaires par campagne",
        labels={
            "campaign": "Campagne",
            "revenue": "CA (MAD)"
        }
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig)

with right:

    fig = px.pie(
        filtered,
        names="campaign",
        values="transactions",
        hole=0.5,
        title="Répartition des transactions"
    )

    st.plotly_chart(fig)

filtered["average_basket"] = (
    filtered["revenue"]
    / filtered["transactions"].replace(0, float("nan"))
).fillna(0).round(2)

fig = px.bar(
    filtered,
    x="campaign",
    y="average_basket",
    title="Panier moyen par campagne",
    color_discrete_sequence=["#0D9488"],
    labels={
        "campaign": "Campagne",
        "average_basket": "Panier moyen (MAD)"
    }
)

st.plotly_chart(fig)

st.subheader("Détail des campagnes")

st.dataframe(filtered, hide_index=True)

download_data(
    filtered,
    "campaign_performance"
)

st.info(
    "Les campagnes sont attribuées aléatoirement dans les "
    "données simulées. Ces résultats ne mesurent pas "
    "leur efficacité publicitaire réelle ni leur ROI."
)