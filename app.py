import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import load_data
from utils.calculations import build_analysis_data, calculate_kpis
from utils.visualizations import apply_chart_theme, metric_card, rendeKPICard
from utils.sidebar import renderSidebar

st.set_page_config(
    page_title="European Bank | Retention Analytics",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {
        background: #111C2E; border: 1px solid #24334A;
        padding: 16px 18px; border-radius: 12px;
    }
    [data-testid="stMetricLabel"] {color: #A8B6C9;}
    [data-testid="stMetricValue"] {color: #F8FAFC;}
    div[data-testid="stDataFrame"] {border: 1px solid #24334A; border-radius: 10px;}
    .section-note {color: #9CAFC5; font-size: 0.92rem;}
</style>
""", unsafe_allow_html=True)

renderSidebar()

@st.cache_data
def get_dataset():
    raw = load_data()
    return build_analysis_data(raw)

df = get_dataset()
kpis = calculate_kpis(df)

headerLeft,headerRight = st.columns([3,1.2])

with headerLeft:
    st.markdown("""
        <h2 style="
            color: #E5E7EB;
            font-size: 27px;
            font-weight: 650;
            margin-bottom: 5px;
        ">
            Customer Insights & Retention
        </h2>
        <p style="
            color: #8492A6;
            font-size: 13px;
            margin-top: 0;
        ">
            Customer engagement and product utilization analytics
        </p>
    """,unsafe_allow_html=True)

with headerRight:
    st.markdown(
        "<div style='height: 8px;'></div>",
        unsafe_allow_html=True
    )

    customerSearch = st.text_input(
        "Find Customer ID",
        placeholder="Enter Customer ID",
        label_visibility="collapsed"
    )

st.markdown(
    "<div style='height: 12px;'></div>",
    unsafe_allow_html=True
)

c1, c2, c3, c4 = st.columns(4,gap="medium")

with c1:
    rendeKPICard(
        "Total Customers",
        f"{kpis['total_customers']:,}",
        "Entire customer base",
        "👥",
        "#38BDF8"
    )


with c2:
    rendeKPICard(
        "Retention Rate",
        f"{kpis['retention_rate']:.2f}%",
        "Customers retained",
        "✓",
        "#2DD4BF"
    )

with c3:
    rendeKPICard(
        "Churn Rate",
        f"{kpis['churn_rate']:.2f}%",
        "Customers exited",
        "↗",
        "#FB923C"
    )

with c4:
    rendeKPICard(
        "Active Members",
        f"{kpis['active_customers']:,}",
        "Engagement Indicator",
        "⚡",
        "#818CF8"
    )

st.markdown("### Customer base")
col1,col2 = st.columns([1,1],gap="medium")
with col1:
    st.markdown("#### Retention Distribution")
    status = (
        df["Exited"]
        .map({0:"Retained",1:"Exited"})
        .value_counts()
        .rename_axis("Status")
        .reset_index(name="Customers")
    )
    fig = px.pie(
        status,
        names="Status",
        values="Customers",
        hole=0.68,
        color="Status",
        color_discrete_map={
            "Retained": "#3B82F6",
            "Exited": "#F97316"
        }
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        textfont=dict(size=13,color="#FFFFFF"),
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Customers: %{value:,}<br>"
            "Share: %{percent}"
            "<extra></extra>"
        ),
        marker=dict(
            line=dict(color="#0B1120",width=3)
        )
    )
    fig.update_layout(
        annotations=[
            dict(
                text=f"<b>{len(df):,}</b><br><span style='font-size:11px'>Customers</span>",
                x=0.5,
                y=0.5,
                font=dict(size=20,color="#e5e7eb"),
                showarrow=False
            )
        ],
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.12,
            xanchor="center",
            x=0.5
        )
    )
    st.plotly_chart(
        apply_chart_theme(fig,330),
        use_container_width=True,
        config={"displayModeBar":False}
    )
with col2:

    st.markdown("#### Geographic Distribution")

    geo = (
        df.groupby("Geography")
        .size()
        .reset_index(name="Customers")
        .sort_values("Customers", ascending=True)
    )

    fig = px.bar(
        geo,
        x="Customers",
        y="Geography",
        orientation="h",
        color="Geography",
        text="Customers",
        color_discrete_map={
            "France": "#3B82F6",
            "Germany": "#818CF8",
            "Spain": "#2DD4BF"
        }
    )

    fig.update_traces(
        texttemplate="%{text:,}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Customers: %{x:,}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title="Number of Customers",
        yaxis_title="",
        bargap=0.55,
        xaxis=dict(
            showgrid=True,
            gridcolor="rgba(148,163,184,0.12)"
        )
    )

    st.plotly_chart(
        apply_chart_theme(fig, 330),
        use_container_width=True,
        config={"displayModeBar": False}
    )

st.markdown("### Product Utilization & Retention")

product_stats = (
    df.groupby("NumOfProducts")
    .agg(
        Customers=("CustomerId", "count"),
        Retained=("Exited", lambda x: (x == 0).sum())
    )
    .reset_index()
)

product_stats["Retention_Rate"] = (
    product_stats["Retained"] / product_stats["Customers"] * 100
)

product_stats["Customer_Share"] = (
    product_stats["Customers"] / len(df) * 100
)

col1, col2 = st.columns(2, gap="medium")

with col1:

    st.markdown("#### Customer Distribution")

    fig = px.bar(
        product_stats,
        x="NumOfProducts",
        y="Customers",
        color="NumOfProducts",
        text="Customers",
        color_discrete_sequence=[
            "#3B82F6",
            "#818CF8",
            "#2DD4BF",
            "#F97316"
        ]
    )

    fig.update_traces(
        texttemplate="%{text:,}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "Products: %{x}<br>"
            "Customers: %{y:,}<br>"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title="Number of Products",
        yaxis_title="Customers",
        bargap=0.45
    )

    st.plotly_chart(
        apply_chart_theme(fig, 330),
        use_container_width=True,
        config={"displayModeBar": False}
    )

with col2:

    st.markdown("#### Retention by Product Count")

    fig = px.bar(
        product_stats,
        x="NumOfProducts",
        y="Retention_Rate",
        color="Retention_Rate",
        text="Retention_Rate",
        color_continuous_scale=[
            "#F97316",
            "#818CF8",
            "#2DD4BF"
        ]
    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "Products: %{x}<br>"
            "Retention: %{y:.2f}%<br>"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        coloraxis_showscale=False,
        xaxis_title="Number of Products",
        yaxis_title="Retention Rate (%)",
        yaxis=dict(range=[0, 110]),
        bargap=0.45
    )

    st.plotly_chart(
        apply_chart_theme(fig, 330),
        use_container_width=True,
        config={"displayModeBar": False}
    )

best_product = product_stats.loc[
    product_stats["Retention_Rate"].idxmax()
]

st.html(
    f"""
    <div style="
        background-color: #151D2E;
        border: 1px solid #26354D;
        border-left: 3px solid #2DD4BF;
        border-radius: 8px;
        padding: 14px 18px;
        margin-top: 5px;
    ">
        <div style="
            color: #94A3B8;
            font-size: 11px;
            font-weight: 600;
        ">
            HIGHEST RETENTION PRODUCT CATEGORY
        </div>

        <div style="
            color: #2DD4BF;
            font-size: 23px;
            font-weight: 650;
            margin-top: 5px;
        ">
            {int(best_product['NumOfProducts'])} Products
        </div>

        <div style="
            color: #CBD5E1;
            font-size: 12px;
            margin-top: 4px;
        ">
            Retention rate of {best_product['Retention_Rate']:.2f}%
            across {int(best_product['Customers']):,} customers.
        </div>
    </div>
    """
)



st.markdown("### Customer Engagement & Activity")

engagement_stats = (
    df.groupby("EngagementLevel")
    .agg(
        Customers=("CustomerId", "count"),
        Retained=("Exited", lambda x: (x == 0).sum())
    )
    .reset_index()
)

engagement_stats["Retention_Rate"] = (
    engagement_stats["Retained"]
    / engagement_stats["Customers"] * 100
)

engagement_order = [
    "Disengaged",
    "Moderately Engaged",
    "Highly Engaged"
]

engagement_stats["EngagementLevel"] = pd.Categorical(
    engagement_stats["EngagementLevel"],
    categories=engagement_order,
    ordered=True
)

engagement_stats = engagement_stats.sort_values("EngagementLevel")

col1, col2 = st.columns(2, gap="medium")

with col1:

    st.markdown("#### Retention by Engagement Level")

    fig = px.bar(
        engagement_stats,
        x="EngagementLevel",
        y="Retention_Rate",
        color="EngagementLevel",
        text="Retention_Rate",
        color_discrete_map={
            "Disengaged": "#F97316",
            "Moderately Engaged": "#818CF8",
            "Highly Engaged": "#2DD4BF"
        }
    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Retention: %{y:.2f}%"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title="Engagement Level",
        yaxis_title="Retention Rate (%)",
        yaxis=dict(range=[0, 110]),
        bargap=0.45
    )

    st.plotly_chart(
        apply_chart_theme(fig, 340),
        use_container_width=True,
        config={"displayModeBar": False}
    )

with col2:

    st.markdown("#### Customer Distribution")

    fig = px.pie(
        engagement_stats,
        names="EngagementLevel",
        values="Customers",
        hole=0.65,
        color="EngagementLevel",
        color_discrete_map={
            "Disengaged": "#F97316",
            "Moderately Engaged": "#818CF8",
            "Highly Engaged": "#2DD4BF"
        }
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Customers: %{value:,}<br>"
            "Share: %{percent}"
            "<extra></extra>"
        ),
        marker=dict(
            line=dict(color="#0B1120", width=3)
        )
    )

    fig.update_layout(
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5
        ),
        annotations=[
            dict(
                text=f"<b>{len(df):,}</b><br>"
                     "<span style='font-size:11px'>Customers</span>",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=20, color="#E5E7EB")
            )
        ]
    )

    st.plotly_chart(
        apply_chart_theme(fig, 340),
        use_container_width=True,
        config={"displayModeBar": False}
    )


st.markdown("### Key notebook indicators")
a, b, c, d = st.columns(4)
a.metric("Engagement Retention Ratio", f"{kpis['err']:.2f} pp")
b.metric("High Balance Disengagement Rate", f"{kpis['hbdr']:.2f}%")
c.metric("Credit card stickiness", f"{kpis['ccss']:.2f} pp")
d.metric("Sticky customer share", f"{kpis['sticky_share']:.2f}%")

st.markdown(
    '<p class="section-note">Interpretation note: these are descriptive associations from the supplied dataset, not causal estimates. '
    'The notebook-specific classifications and formulas are retained as written.</p>',
    unsafe_allow_html=True
)
