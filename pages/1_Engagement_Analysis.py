import streamlit as st
import pandas as pd
import plotly.express as px

from utils.data_loader import load_data
from utils.calculations import build_analysis_data
from utils.visualizations import apply_chart_theme, rendeKPICard
from utils.sidebar import renderSidebar

st.set_page_config(
    page_title="Engagement Analysis | European Bank",
    page_icon="🏦", layout="wide"
    )
st.title("Customer Engagement Analysis")
st.caption("Engagement classifications and analysis are reproduced from the supplied notebook.")

renderSidebar()

@st.cache_data
def data():
    return build_analysis_data(load_data())
df = data()

st.html(
    """
    <h2 style="color:#E5E7EB; font-size:27px; margin-bottom:4px;">
        Customer Engagement Analysis
    </h2>
    <p style="color:#8492A6; font-size:13px; margin-top:0;">
        Understanding the relationship between customer engagement and retention
    </p>
    """)

total = len(df)

active_retained = len(
    df[(df["Exited"] == 0) & (df["IsActiveMember"] == 1)]
)

inactive_retained = len(
    df[(df["Exited"] == 0) & (df["IsActiveMember"] == 0)]
)

arr = (active_retained / total) * 100
irr = (inactive_retained / total) * 100
err = arr - irr

active_customers = (df["IsActiveMember"] == 1).sum()

st.markdown("### Engagement Performance")

c1, c2, c3, c4 = st.columns(4, gap="medium")

with c1:
    rendeKPICard(
        "Engagement Retention Ratio",
        f"{err:.2f}%",
        "Active retention ratio minus inactive retention ratio",
        "⚡",
        "#2DD4BF"
    )

with c2:
    rendeKPICard(
        "Active Retention Ratio",
        f"{arr:.2f}%",
        "Active retained / total customers",
        "✓",
        "#38BDF8"
    )

with c3:
    rendeKPICard(
        "Inactive Retention Ratio",
        f"{irr:.2f}%",
        "Inactive retained / total customers",
        "○",
        "#818CF8"
    )

with c4:
    rendeKPICard(
        "Active Customers",
        f"{active_customers:,}",
        "Customers marked as active",
        "👥",
        "#FBBF24"
    )

st.markdown("### Engagement Status Analysis")

graph = df.groupby("EngagementStatus")["Exited"].agg(
    Total="count",
    Churned="sum"
)

graph = graph.drop(
    index=["ActiveEngaged", "InactiveDisengaged"],
    errors="ignore"
)

graph["Retained"] = graph["Total"] - graph["Churned"]

graph["ChurnRate"] = (
    graph["Churned"] / graph["Total"]
) * 100

graph["RetentionRate"] = (
    graph["Retained"] / graph["Total"]
) * 100

graph = graph.reset_index()

status_order = [
    "ActiveLowProduct",
    "InactiveHighBalance",
    "Others"
]

graph["EngagementStatus"] = pd.Categorical(
    graph["EngagementStatus"],
    categories=status_order,
    ordered=True
)

graph = graph.sort_values("EngagementStatus")

status_plot = graph.melt(
    id_vars=["EngagementStatus", "Total"],
    value_vars=["ChurnRate", "RetentionRate"],
    var_name="Metric",
    value_name="Percentage"
)

fig = px.bar(
    status_plot,
    x="EngagementStatus",
    y="Percentage",
    color="Metric",
    barmode="group",
    text="Percentage",
    color_discrete_map={
        "ChurnRate": "#F97316",
        "RetentionRate": "#38BDF8"
    }
)

fig.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    xaxis_title="Engagement Status",
    yaxis_title="Percentage (%)",
    yaxis=dict(range=[0, 115]),
    bargap=0.25,
    legend_title=""
)

st.plotly_chart(
    apply_chart_theme(fig, 400),
    use_container_width=True,
    config={"displayModeBar": False}
)

st.markdown("### Balance vs Activity")

balCat = df.groupby(
    "BalanceCategory",
    observed=False
)["IsActiveMember"].agg(["count", "sum", "mean"])

balCat["mean"] = balCat["mean"] * 100
balCat["Inactive(%)"] = 100 - balCat["mean"]

balCat.columns = [
    "Total",
    "Active",
    "Active(%)",
    "Inactive(%)"
]

balance_plot = balCat.reset_index().melt(
    id_vars=["BalanceCategory", "Total"],
    value_vars=["Active(%)", "Inactive(%)"],
    var_name="Activity",
    value_name="Percentage"
)

fig = px.bar(
    balance_plot,
    x="BalanceCategory",
    y="Percentage",
    color="Activity",
    barmode="stack",
    text="Percentage",
    color_discrete_map={
        "Active(%)": "#38BDF8",
        "Inactive(%)": "#F97316"
    }
)

fig.update_traces(
    texttemplate="%{text:.1f}%",
    textposition="inside",
    hovertemplate=(
        "<b>%{x}</b><br>"
        "%{legendgroup}: %{y:.2f}%"
        "<extra></extra>"
    )
)

fig.update_layout(
    xaxis_title="Balance Category",
    yaxis_title="Customer Distribution (%)",
    yaxis=dict(range=[0, 100]),
    legend_title=""
)

st.plotly_chart(
    apply_chart_theme(fig, 400),
    use_container_width=True,
    config={"displayModeBar": False}
)


st.markdown("### Engagement Threshold & Retention")

engagement = df.groupby(
    "EngagementLevel"
).agg(
    Customers=("CustomerId", "count"),
    Churned=("Exited", "sum"),
    ChurnRate=("Exited", "mean")
)

engagement["RetentionRate"] = (
    1 - engagement["ChurnRate"]
) * 100

engagement["ChurnRate"] *= 100

engagement = engagement.round(2).reset_index()

engagement_order = [
    "Disengaged",
    "Moderately Engaged",
    "Highly Engaged"
]

engagement["EngagementLevel"] = pd.Categorical(
    engagement["EngagementLevel"],
    categories=engagement_order,
    ordered=True
)

engagement = engagement.sort_values("EngagementLevel")

fig = px.bar(
    engagement,
    x="EngagementLevel",
    y="RetentionRate",
    color="EngagementLevel",
    text="RetentionRate",
    color_discrete_map={
        "Disengaged": "#F97316",
        "Moderately Engaged": "#818CF8",
        "Highly Engaged": "#2DD4BF"
    }
)

fig.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    showlegend=False,
    xaxis_title="Engagement Level",
    yaxis_title="Retention Rate (%)",
    yaxis=dict(range=[0, 110])
)

st.plotly_chart(
    apply_chart_theme(fig, 400),
    use_container_width=True,
    config={"displayModeBar": False}
)


st.markdown("### Understanding ERR")

st.html(
    f"""
    <div style="
        background-color:#151D2E;
        border:1px solid #26354D;
        border-left:3px solid #2DD4BF;
        border-radius:8px;
        padding:18px;
    ">
        <div style="color:#94A3B8;font-size:12px;">
            ENGAGEMENT RETENTION RATIO
        </div>

        <div style="
            color:#2DD4BF;
            font-size:28px;
            font-weight:650;
            margin:8px 0;
        ">
            {err:.2f}%
        </div>

        <div style="color:#CBD5E1;font-size:13px;">
            Active Retention Ratio: {arr:.2f}%<br>
            Inactive Retention Ratio: {irr:.2f}%
        </div>

        <div style="
            color:#94A3B8;
            font-size:12px;
            margin-top:12px;
        ">
            ERR = Active Retention Ratio - Inactive Retention Ratio
        </div>
    </div>
    """)

st.caption(
    "ERR measures the difference between active and inactive retained "
    "customers as a percentage of the entire customer base. "
    "It is a descriptive measure, not a causal estimate."
)