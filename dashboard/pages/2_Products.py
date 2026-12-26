import streamlit as st
import plotly.express as px

from utils.data_loader import (
    setup_page,
    load_or_stop,
    format_number,
    format_mad,
    download_data
)


setup_page("Analyse des produits")

products = load_or_stop("sales_by_product")

selected_products = st.multiselect(
    "Sélectionner les produits",
    options=sorted(products["product"].unique()),
    default=sorted(products["product"].unique())
)

filtered = products[
    products["product"].isin(selected_products)
]

if filtered.empty:

    st.warning("Sélectionnez au moins un produit.")

    st.stop()

best_product = filtered.loc[
    filtered["quantity"].idxmax()
]

col1, col2, col3 = st.columns(3)

col1.metric(
    "Articles vendus",
    format_number(filtered["quantity"].sum())
)

col2.metric(
    "Chiffre d'affaires",
    format_mad(filtered["revenue"].sum())
)

col3.metric(
    "Produit le plus vendu",
    best_product["product"]
)

st.divider()

metric = st.radio(
    "Classer les produits selon",
    options=["revenue", "quantity"],
    format_func=lambda value: {
        "revenue": "Chiffre d'affaires",
        "quantity": "Quantité vendue"
    }[value],
    horizontal=True
)

fig = px.bar(
    filtered.sort_values(metric),
    x=metric,
    y="product",
    orientation="h",
    color=metric,
    color_continuous_scale="Blues",
    title="Classement des produits",
    labels={
        "product": "Produit",
        "revenue": "CA (MAD)",
        "quantity": "Quantité vendue"
    }
)

fig.update_layout(coloraxis_showscale=False)

st.plotly_chart(fig)

fig = px.pie(
    filtered,
    names="product",
    values="revenue",
    hole=0.50,
    title="Contribution des produits au chiffre d'affaires"
)

st.plotly_chart(fig)

st.subheader("Détail des produits")

st.dataframe(
    filtered.sort_values(
        metric,
        ascending=False
    ),
    hide_index=True
)

download_data(filtered, "sales_by_product")