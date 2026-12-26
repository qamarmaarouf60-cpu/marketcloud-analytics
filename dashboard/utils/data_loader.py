import os
import math
import pandas as pd

from pathlib import Path


DASHBOARD_DIR = Path(__file__).resolve().parents[1]

RESULTS_DIR = Path(
    os.getenv(
        "RESULTS_DIR",
        str(DASHBOARD_DIR.parent / "results")
    )
)


SCHEMAS = {
    "revenue_by_city": [
        "city", "revenue"
    ],

    "sales_by_product": [
        "product", "quantity", "revenue"
    ],

    "monthly_sales": [
        "month", "quantity", "revenue"
    ],

    "campaign_performance": [
        "campaign", "transactions", "quantity", "revenue"
    ]
}


def load_data(name, results_dir=None):

    if name not in SCHEMAS:
        raise ValueError(f"Analyse inconnue : {name}")

    folder = (
        Path(results_dir)
        if results_dir is not None
        else RESULTS_DIR
    )

    path = folder / f"{name}.tsv"

    if not path.is_file():
        raise FileNotFoundError(
            f"Fichier de resultats introuvable : {path}"
        )

    columns = SCHEMAS[name]

    df = pd.read_csv(
        path,
        sep="\t",
        header=None,
        encoding="utf-8",
        keep_default_na=False
    )

    if df.empty or len(df.columns) != len(columns):
        raise ValueError(
            f"Format incorrect : {path.name}"
        )

    df.columns = columns

    key = columns[0]

    df[key] = df[key].astype(str).str.strip()

    if df[key].eq("").any() or df[key].duplicated().any():
        raise ValueError(
            f"Cles vides ou dupliquees : {path.name}"
        )

    for column in ["quantity", "transactions", "revenue"]:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="raise"
            )

            if not df[column].map(math.isfinite).all():
                raise ValueError("Valeur non finie.")

            if (df[column] < 0).any():
                raise ValueError("Valeur negative.")

            if column != "revenue":

                if (df[column] % 1 != 0).any():
                    raise ValueError("Quantite non entiere.")

                df[column] = df[column].astype(int)

    return df


def load_revenue_by_city():

    return load_data("revenue_by_city")


def load_sales_by_product():

    return load_data("sales_by_product")


def load_monthly_sales():

    return load_data("monthly_sales").sort_values("month")


def load_campaign_performance():

    return load_data("campaign_performance")


def calculate_kpis(campaigns):

    revenue = float(campaigns["revenue"].sum())

    transactions = int(campaigns["transactions"].sum())

    quantity = int(campaigns["quantity"].sum())

    average_basket = (
        revenue / transactions
        if transactions > 0
        else 0
    )

    return {
        "revenue": revenue,
        "transactions": transactions,
        "quantity": quantity,
        "average_basket": average_basket
    }


def format_number(value):

    return f"{value:,.0f}".replace(",", " ")


def format_mad(value):

    formatted = f"{value:,.2f}"

    formatted = formatted.replace(",", " ")
    formatted = formatted.replace(".", ",")

    return f"{formatted} MAD"


def setup_page(title):

    import streamlit as st

    st.set_page_config(
        page_title=f"{title} | MarketCloud",
        page_icon="📊",
        layout="wide"
    )

    css_path = DASHBOARD_DIR / "assets" / "style.css"

    if css_path.is_file():

        css = css_path.read_text(encoding="utf-8")

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

    st.sidebar.title("MarketCloud")
    st.sidebar.caption("Hadoop Analytics Platform")

    st.title(title)


def load_or_stop(name):

    import streamlit as st

    try:

        return load_data(name)

    except (OSError, ValueError) as error:

        st.error(str(error))

        st.info(
            "Exportez les resultats HDFS avec "
            "dashboard/export_results.sh."
        )

        st.stop()


def download_data(df, filename):

    import streamlit as st

    st.download_button(
        label="Télécharger les résultats CSV",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"{filename}.csv",
        mime="text/csv"
    )