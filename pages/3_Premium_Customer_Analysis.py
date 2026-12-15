
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from utils.data_loader import load_data
from utils.calculations import build_analysis_data
from utils.visualizations import apply_chart_theme, rendeKPICard
from utils.sidebar import renderSidebar


st.set_page_config(
    page_title="Premium Customer Analysis",
    page_icon="💎",
    layout="wide"
)

renderSidebar()


@st.cache_data
def get_data():
    df = load_data()
    return build_analysis_data(df)


df = get_data().copy()



balance_threshold = df["Balance"].quantile(0.75)

df["High-Risk Premium"] = np.where(
    (df["Balance"] > balance_threshold) &
    (df["IsActiveMember"] == 1) &
    (df["Exited"] == 0),
    1,
    0
)

df["StickyCustomers"] = np.where(
    (df["NumOfProducts"] > 1) &
    (df["IsActiveMember"] == 1) &
    (df["Exited"] == 0),
    1,
    0
)

df["BalanceCategory"] = pd.cut(
    df["Balance"],
    bins=[-1, 0, 50000, 100000, 150000, 200000, float("inf")],
    labels=[
        "Zero",
        "Low",
        "Lower-Middle",
        "Medium",
        "Upper-Middle",
        "High"
    ]
)

conditions = [
    (df["EstimatedSalary"] > df["Balance"]) &
    ((df["EstimatedSalary"] - df["Balance"]) > 50000),

    (df["EstimatedSalary"] > df["Balance"]) &
    ((df["EstimatedSalary"] - df["Balance"]) < 50000),

    (df["EstimatedSalary"] < df["Balance"]) &
    ((df["Balance"] - df["EstimatedSalary"]) > 50000),

    (df["EstimatedSalary"] < df["Balance"]) &
    ((df["Balance"] - df["EstimatedSalary"]) < 50000)
]

tags = [
    "Balance significantly lower than Salary",
    "Balance slightly lower than Salary",
    "Balance significantly higher than Salary",
    "Balance slightly higher than Salary"
]

df["diff"] = np.select(
    conditions,
    tags,
    default="Same Balance Same Salary"
)



total_customers = len(df)

high_risk_count = int(df["High-Risk Premium"].sum())
high_risk_share = (high_risk_count / total_customers) * 100

sticky_count = int(df["StickyCustomers"].sum())
sticky_share = (sticky_count / total_customers) * 100

high_balance_retained = len(
    df[
        (df["Balance"] > balance_threshold) &
        (df["Exited"] == 0)
    ]
)

high_balance_inactive = len(
    df[
        (df["Balance"] > balance_threshold) &
        (df["IsActiveMember"] == 0) &
        (df["Exited"] == 0)
    ]
)

hbdr = (
    high_balance_inactive / high_balance_retained * 100
    if high_balance_retained > 0 else 0
)



st.title("Premium Customer Analysis")
st.caption(
    "Evaluating high-balance customers, retention strength, "
    "and potential disengagement patterns."
)


st.subheader("Premium Customer Indicators")

c1, c2, c3, c4 = st.columns(4)

with c1:
    rendeKPICard(
        "High-Risk Premium",
        f"{high_risk_count:,}",
        f"{high_risk_share:.2f}% of customers",
        "💎",
        "#8B5CF6"
    )

with c2:
    rendeKPICard(
        "High-Balance Disengagement",
        f"{hbdr:.2f}%",
        f"{high_balance_inactive:,} inactive retained customers",
        "⚠️",
        "#F59E0B"
    )

with c3:
    rendeKPICard(
        "Sticky Customers",
        f"{sticky_count:,}",
        "Active, retained, multi-product customers",
        "🔒",
        "#10B981"
    )

with c4:
    rendeKPICard(
        "Sticky Customer Share",
        f"{sticky_share:.2f}%",
        "Share of total customer base",
        "📈",
        "#3B82F6"
    )


st.divider()


st.subheader("High-Risk Premium Customer Distribution")

premium_counts = (
    df["High-Risk Premium"]
    .value_counts()
    .rename(index={
        0: "Standard / Other",
        1: "High-Risk Premium"
    })
    .rename_axis("Customer Segment")
    .reset_index(name="Customers")
)

fig1 = px.pie(
    premium_counts,
    names="Customer Segment",
    values="Customers",
    hole=0.65
)

fig1.update_traces(
    textinfo="percent+label",
    hovertemplate="%{label}<br>Customers: %{value:,}<extra></extra>"
)

fig1.update_layout(showlegend=False)

apply_chart_theme(fig1)
st.plotly_chart(fig1, use_container_width=True)

st.caption(
    "Notebook definition: Balance above the 75th percentile, "
    "IsActiveMember = 1, and Exited = 0."
)


st.subheader("Balance Category vs Customer Activity")

balance_activity = (
    df.groupby("BalanceCategory", observed=False)["IsActiveMember"]
    .agg(
        Total="count",
        Active="sum",
        ActiveRate="mean"
    )
)

balance_activity["ActiveRate"] *= 100
balance_activity["InactiveRate"] = 100 - balance_activity["ActiveRate"]

balance_activity = balance_activity.reset_index()

fig2 = go.Figure()

fig2.add_trace(go.Bar(
    x=balance_activity["BalanceCategory"].astype(str),
    y=balance_activity["ActiveRate"],
    name="Active",
    hovertemplate="%{x}<br>Active: %{y:.2f}%<extra></extra>"
))

fig2.add_trace(go.Bar(
    x=balance_activity["BalanceCategory"].astype(str),
    y=balance_activity["InactiveRate"],
    name="Inactive",
    hovertemplate="%{x}<br>Inactive: %{y:.2f}%<extra></extra>"
))

fig2.update_layout(
    barmode="stack",
    xaxis_title="Balance Category",
    yaxis_title="Customer Distribution (%)",
    yaxis_range=[0, 100]
)

apply_chart_theme(fig2)
st.plotly_chart(fig2, use_container_width=True)


st.subheader("Salary-Balance Mismatch Detection")

mismatch = (
    df["diff"]
    .value_counts()
    .rename_axis("Mismatch Category")
    .reset_index(name="Customers")
)

mismatch["Percentage"] = (
    mismatch["Customers"] / total_customers
) * 100

fig3 = px.bar(
    mismatch,
    x="Mismatch Category",
    y="Percentage",
    text="Percentage",
    hover_data=["Customers"],
    labels={
        "Mismatch Category": "Mismatch Category",
        "Percentage": "Customers (%)"
    }
)

fig3.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig3.update_layout(
    xaxis_tickangle=-25,
    yaxis_title="Customers (%)",
    showlegend=False
)

apply_chart_theme(fig3)
st.plotly_chart(fig3, use_container_width=True)


st.subheader("Retention Strength — Sticky Customers")

sticky_summary = pd.DataFrame({
    "Category": ["Other Customers", "Sticky Customers"],
    "Customers": [
        total_customers - sticky_count,
        sticky_count
    ]
})

fig4 = px.bar(
    sticky_summary,
    x="Category",
    y="Customers",
    text="Customers",
    labels={
        "Category": "Customer Segment",
        "Customers": "Number of Customers"
    }
)

fig4.update_traces(
    texttemplate="%{text:,}",
    textposition="outside"
)

fig4.update_layout(showlegend=False)

apply_chart_theme(fig4)
st.plotly_chart(fig4, use_container_width=True)


st.subheader("Key Observations")

st.markdown(
    f"""
    - **{high_risk_count:,} customers** satisfy the notebook's
      High-Risk Premium classification.

    - Among retained high-balance customers,
      **{hbdr:.2f}%** are inactive members.

    - **{sticky_count:,} customers ({sticky_share:.2f}%)**
      meet the Sticky Customer definition.

    - Salary-balance mismatch categories provide another way
      to examine differences between estimated salary and
      account balances. These differences do not establish
      a customer's actual financial capacity.
    """
)
