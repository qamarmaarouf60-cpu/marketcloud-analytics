import streamlit as st
import plotly.express as px

from utils.data_loader import (
    setup_page,
    load_or_stop,
    format_mad,
    format_number,
    download_data
)


setup_page("Analyse des ventes")

cities = load_or_stop("revenue_by_city")

monthly = load_or_stop(
    "monthly_sales"
).sort_values("month")

st.subheader("Ventes par ville")

selected_cities = st.multiselect(
    "Sélectionner les villes",
    options=sorted(cities["city"].unique()),
    default=sorted(cities["city"].unique())
)

filtered_cities = cities[
    cities["city"].isin(selected_cities)
]

col1, col2 = st.columns(2)

col1.metric(
    "CA des villes sélectionnées",
    format_mad(filtered_cities["revenue"].sum())
)

col2.metric(
    "Nombre de villes",
    len(filtered_cities)
)

fig = px.bar(
    filtered_cities.sort_values("revenue"),
    x="revenue",
    y="city",
    orientation="h",
    color="revenue",
    color_continuous_scale="Teal",
    labels={
        "city": "Ville",
        "revenue": "Chiffre d'affaires (MAD)"
    }
)

fig.update_layout(coloraxis_showscale=False)

st.plotly_chart(fig)

st.dataframe(filtered_cities, hide_index=True)

download_data(
    filtered_cities,
    "revenue_by_city"
)

st.divider()

st.subheader("Évolution mensuelle")

months = monthly["month"].tolist()

col1, col2 = st.columns(2)

with col1:

    start_month = st.selectbox(
        "Mois de début",
        months
    )

with col2:

    end_month = st.selectbox(
        "Mois de fin",
        months,
        index=len(months) - 1
    )

if start_month > end_month:

    st.warning("La période sélectionnée est incorrecte.")

    st.stop()

filtered_monthly = monthly[
    (monthly["month"] >= start_month)
    & (monthly["month"] <= end_month)
]

col1, col2 = st.columns(2)

col1.metric(
    "CA de la période",
    format_mad(filtered_monthly["revenue"].sum())
)

col2.metric(
    "Articles vendus",
    format_number(filtered_monthly["quantity"].sum())
)

fig = px.line(
    filtered_monthly,
    x="month",
    y="revenue",
    markers=True,
    title="Chiffre d'affaires mensuel",
    color_discrete_sequence=["#0D9488"],
    labels={
        "month": "Mois",
        "revenue": "CA (MAD)"
    }
)

st.plotly_chart(fig)

fig = px.bar(
    filtered_monthly,
    x="month",
    y="quantity",
    title="Quantités vendues par mois",
    color_discrete_sequence=["#2563EB"],
    labels={
        "month": "Mois",
        "quantity": "Quantité"
    }
)

st.plotly_chart(fig)

st.dataframe(filtered_monthly, hide_index=True)

download_data(
    filtered_monthly,
    "monthly_sales"
)