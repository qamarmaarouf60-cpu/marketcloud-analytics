import streamlit as st
import plotly.express as px

from utils.data_loader import (
    setup_page,
    load_or_stop,
    calculate_kpis,
    format_number,
    format_mad
)


setup_page("MarketCloud Analytics")

st.caption(
    "Plateforme d'analyse distribuée des ventes — "
    "Données commerciales simulées"
)

cities = load_or_stop("revenue_by_city")
products = load_or_stop("sales_by_product")
monthly = load_or_stop("monthly_sales")
campaigns = load_or_stop("campaign_performance")

kpis = calculate_kpis(campaigns)

st.subheader("Indicateurs clés")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Chiffre d'affaires",
    format_mad(kpis["revenue"])
)

col2.metric(
    "Transactions",
    format_number(kpis["transactions"])
)

col3.metric(
    "Articles vendus",
    format_number(kpis["quantity"])
)

col4.metric(
    "Panier moyen",
    format_mad(kpis["average_basket"])
)

st.divider()

left, right = st.columns([3, 2])

with left:

    fig = px.area(
        monthly.sort_values("month"),
        x="month",
        y="revenue",
        title="Évolution mensuelle du chiffre d'affaires",
        labels={
            "month": "Mois",
            "revenue": "Chiffre d'affaires (MAD)"
        },
        color_discrete_sequence=["#0D9488"]
    )

    st.plotly_chart(fig)

with right:

    fig = px.bar(
        cities.sort_values("revenue"),
        x="revenue",
        y="city",
        orientation="h",
        title="Chiffre d'affaires par ville",
        labels={
            "city": "Ville",
            "revenue": "Chiffre d'affaires (MAD)"
        },
        color="revenue",
        color_continuous_scale="Teal"
    )

    fig.update_layout(coloraxis_showscale=False)

    st.plotly_chart(fig)

left, right = st.columns(2)

with left:

    top_products = products.nlargest(5, "revenue")

    fig = px.bar(
        top_products.sort_values("revenue"),
        x="revenue",
        y="product",
        orientation="h",
        title="Top 5 produits par chiffre d'affaires",
        color_discrete_sequence=["#2563EB"],
        labels={
            "product": "Produit",
            "revenue": "Chiffre d'affaires (MAD)"
        }
    )

    st.plotly_chart(fig)

with right:

    fig = px.pie(
        campaigns,
        names="campaign",
        values="revenue",
        hole=0.55,
        title="Répartition du CA par campagne"
    )

    st.plotly_chart(fig)

st.divider()

st.caption(
    "Source : résultats Apache Hadoop MapReduce exportés depuis HDFS."
)