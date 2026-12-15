import streamlit as st
import plotly.express as px
import pandas as pd

from utils.data_loader import load_data
from utils.calculations import build_analysis_data
from utils.visualizations import apply_chart_theme,rendeKPICard
from utils.sidebar import renderSidebar

st.set_page_config(page_title="Product Analysis", page_icon="📦", layout="wide")

renderSidebar()

@st.cache_data
def data():
    return build_analysis_data(load_data())
df = data()

st.title("Product Utilization Analysis")
st.caption(
    "Understanding the relationship between product adoption "
    "and customer retention."
)

product_analysis = (
    df.groupby("NumOfProducts")["Exited"]
    .agg(
        Customers="count",
        ChurnRate="mean"
    )
)

product_analysis["ChurnRate"] *= 100
product_analysis["RetentionRate"] = 100 - product_analysis["ChurnRate"]

product_class = df.groupby(
    df["NumOfProducts"].eq(1).map({
        True: "SingleProd",
        False: "MultiProd"
    })
)["Exited"].agg(
    Customers="count",
    Churn="mean"
)

product_class["Churn"] *= 100
product_class["Retention"] = 100 - product_class["Churn"]

pdi = product_analysis[["Customers", "RetentionRate"]].copy()
pdi = pdi.rename(columns={"RetentionRate": "PDI"})

single_retention = product_class.loc["SingleProd", "Retention"]
multi_retention = product_class.loc["MultiProd", "Retention"]

two_product_retention = product_analysis.loc[2, "RetentionRate"]

retention_difference = multi_retention - single_retention


st.subheader("Product Retention Indicators")

c1, c2, c3, c4 = st.columns(4)

with c1:
    rendeKPICard(
        "Single Product Retention",
        f"{single_retention:.2f}%",
        "Customers using one product",
        "📦",
        "#F59E0B"
    )

with c2:
    rendeKPICard(
        "Multi Product Retention",
        f"{multi_retention:.2f}%",
        "Customers using multiple products",
        "📊",
        "#3B82F6"
    )

with c3:
    rendeKPICard(
        "2-Product Retention",
        f"{two_product_retention:.2f}%",
        "Highest retention among product groups",
        "✓",
        "#10B981"
    )

with c4:
    rendeKPICard(
        "Retention Difference",
        f"+{retention_difference:.2f} pp",
        "Multi-product vs single-product",
        "↗",
        "#8B5CF6"
    )

st.divider()

st.subheader("Churn Rate by Number of Products")

fig1 = px.bar(
    product_analysis.reset_index(),
    x="NumOfProducts",
    y="ChurnRate",
    text="ChurnRate",
    hover_data=["Customers"],
    labels={
        "NumOfProducts": "Number of Products",
        "ChurnRate": "Churn Rate (%)",
        "Customers": "Customers"
    }
)

fig1.update_xaxes(type='category')

fig1.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig1.update_layout(
    yaxis_title="Churn Rate (%)",
    xaxis_title="Number of Products",
    yaxis_range=[
        0,
        min(110, product_analysis["ChurnRate"].max() + 15)
    ],
    showlegend=False
)

apply_chart_theme(fig1)
st.plotly_chart(fig1, use_container_width=True)


st.subheader("Single vs Multi-Product Retention")

fig2 = px.bar(
    product_class.rename_axis("index").reset_index(),
    x="index",
    y="Retention",
    text="Retention",
    hover_data=["Customers"],
    labels={
        "index": "Customer Type",
        "Retention": "Retention Rate (%)",
        "Customers": "Customers"
    }
)

fig2.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig2.update_layout(
    xaxis_title="Customer Type",
    yaxis_title="Retention Rate (%)",
    yaxis_range=[0, 110],
    showlegend=False
)

apply_chart_theme(fig2)
st.plotly_chart(fig2, use_container_width=True)


st.subheader("Product Depth Index")

st.caption(
    "PDI represents the retention percentage of customers "
    "within each product-count group."
)

fig3 = px.bar(
    pdi.reset_index(),
    x="NumOfProducts",
    y="PDI",
    text="PDI",
    hover_data=["Customers"],
    labels={
        "NumOfProducts": "Number of Products",
        "PDI": "Product Depth Index (%)",
        "Customers": "Customers"
    }
)

fig3.update_xaxes(type='category')

fig3.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig3.update_layout(
    xaxis_title="Number of Products",
    yaxis_title="Retention Rate (%)",
    yaxis_range=[0, 110],
    showlegend=False
)

apply_chart_theme(fig3)
st.plotly_chart(fig3, use_container_width=True)


st.subheader("Key Observations")

st.markdown(
    f"""
    - Customers using multiple products have a retention rate of
      **{multi_retention:.2f}%**, compared with
      **{single_retention:.2f}%** for single-product customers.

    - This represents a difference of
      **{retention_difference:.2f} percentage points**.

    - Customers using two products have a retention rate of
      **{two_product_retention:.2f}%**.

    - Product count alone does not establish causation.
      The three- and four-product groups should be interpreted
      cautiously because their customer counts are relatively small.
    """
)