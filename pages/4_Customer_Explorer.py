
import streamlit as st
import pandas as pd

from utils.data_loader import load_data
from utils.calculations import build_analysis_data
from utils.sidebar import renderSidebar


st.set_page_config(
    page_title="Customer Explorer",
    page_icon="🔎",
    layout="wide"
)

renderSidebar()


@st.cache_data
def get_data():
    df = load_data()
    return build_analysis_data(df)


df = get_data().copy()


st.title("Customer Explorer")
st.caption(
    "Explore individual customer records using demographic, "
    "financial, and engagement filters."
)


st.subheader("Customer Filters")

col1, col2, col3 = st.columns(3)

with col1:
    geography_options = ["All"] + sorted(
        df["Geography"].dropna().unique().tolist()
    )

    selected_geography = st.selectbox(
        "Geography",
        geography_options
    )

with col2:
    gender_options = ["All"] + sorted(
        df["Gender"].dropna().unique().tolist()
    )

    selected_gender = st.selectbox(
        "Gender",
        gender_options
    )

with col3:
    product_options = sorted(
        df["NumOfProducts"].dropna().unique().tolist()
    )

    selected_products = st.multiselect(
        "Number of Products",
        product_options,
        default=product_options
    )


col4, col5, col6 = st.columns(3)

with col4:
    activity_filter = st.selectbox(
        "Activity Status",
        ["All", "Active", "Inactive"]
    )

with col5:
    exit_filter = st.selectbox(
        "Customer Status",
        ["All", "Retained", "Exited"]
    )

with col6:
    card_filter = st.selectbox(
        "Credit Card",
        ["All", "Has Card", "No Card"]
    )


filtered_df = df.copy()

if selected_geography != "All":
    filtered_df = filtered_df[
        filtered_df["Geography"] == selected_geography
    ]

if selected_gender != "All":
    filtered_df = filtered_df[
        filtered_df["Gender"] == selected_gender
    ]

filtered_df = filtered_df[
    filtered_df["NumOfProducts"].isin(selected_products)
]

if activity_filter == "Active":
    filtered_df = filtered_df[
        filtered_df["IsActiveMember"] == 1
    ]
elif activity_filter == "Inactive":
    filtered_df = filtered_df[
        filtered_df["IsActiveMember"] == 0
    ]

if exit_filter == "Retained":
    filtered_df = filtered_df[
        filtered_df["Exited"] == 0
    ]
elif exit_filter == "Exited":
    filtered_df = filtered_df[
        filtered_df["Exited"] == 1
    ]

if card_filter == "Has Card":
    filtered_df = filtered_df[
        filtered_df["HasCrCard"] == 1
    ]
elif card_filter == "No Card":
    filtered_df = filtered_df[
        filtered_df["HasCrCard"] == 0
    ]


st.divider()

search_query = st.text_input(
    "Search by Customer ID or Surname",
    placeholder="Enter a customer ID or surname..."
)

if search_query.strip():
    query = search_query.strip()

    search_mask = (
        filtered_df["CustomerId"].astype(str).str.contains(
            query, case=False, na=False
        )
        |
        filtered_df["Surname"].astype(str).str.contains(
            query, case=False, na=False
        )
    )

    filtered_df = filtered_df[search_mask]


st.subheader("Customer Records")

total_results = len(filtered_df)

active_results = int(
    (filtered_df["IsActiveMember"] == 1).sum()
)

exited_results = int(
    (filtered_df["Exited"] == 1).sum()
)

retention_rate = (
    (total_results - exited_results) / total_results * 100
    if total_results > 0 else 0
)

k1, k2, k3, k4 = st.columns(4)

k1.metric("Matching Customers", f"{total_results:,}")
k2.metric("Active Customers", f"{active_results:,}")
k3.metric("Exited Customers", f"{exited_results:,}")
k4.metric("Retention Rate", f"{retention_rate:.2f}%")


display_columns = [
    "CustomerId",
    "Surname",
    "Geography",
    "Gender",
    "Age",
    "Tenure",
    "Balance",
    "NumOfProducts",
    "HasCrCard",
    "IsActiveMember",
    "EstimatedSalary",
    "Exited"
]

optional_columns = [
    "EngagementLevel",
    "EngagementStatus",
    "BalanceCategory",
    "High-Risk Premium",
    "StickyCustomers"
]

for column in optional_columns:
    if column in filtered_df.columns:
        display_columns.append(column)


if filtered_df.empty:
    st.warning("No customers match the selected filters.")

else:
    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    csv_data = filtered_df[display_columns].to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered Customers",
        data=csv_data,
        file_name="filtered_customers.csv",
        mime="text/csv"
    )


st.divider()
st.subheader("Individual Customer Details")

if filtered_df.empty:
    st.info("No customer details are available for the current filters.")

else:
    customer_ids = filtered_df["CustomerId"].tolist()

    selected_customer = st.selectbox(
        "Select a Customer ID",
        customer_ids
    )

    customer = filtered_df[
        filtered_df["CustomerId"] == selected_customer
    ].iloc[0]


    st.markdown(
        f"### {customer['Surname']} "
        f"({customer['CustomerId']})"
    )

    d1, d2, d3, d4 = st.columns(4)

    d1.metric("Age", f"{customer['Age']}")
    d2.metric("Balance", f"{customer['Balance']:,.2f}")
    d3.metric("Products", f"{customer['NumOfProducts']}")
    d4.metric(
        "Estimated Salary",
        f"{customer['EstimatedSalary']:,.2f}"
    )


    profile_col1, profile_col2 = st.columns(2)

    with profile_col1:
        st.markdown("#### Personal Information")

        st.write(f"**Geography:** {customer['Geography']}")
        st.write(f"**Gender:** {customer['Gender']}")
        st.write(f"**Tenure:** {customer['Tenure']} years")
        st.write(
            f"**Credit Score:** {customer['CreditScore']}"
        )

    with profile_col2:
        st.markdown("#### Banking Information")

        st.write(
            f"**Credit Card:** "
            f"{'Yes' if customer['HasCrCard'] == 1 else 'No'}"
        )

        st.write(
            f"**Activity:** "
            f"{'Active' if customer['IsActiveMember'] == 1 else 'Inactive'}"
        )

        st.write(
            f"**Customer Status:** "
            f"{'Exited' if customer['Exited'] == 1 else 'Retained'}"
        )

        if "EngagementLevel" in customer.index:
            st.write(
                f"**Engagement Level:** {customer['EngagementLevel']}"
            )

        if "EngagementStatus" in customer.index:
            st.write(
                f"**Engagement Status:** {customer['EngagementStatus']}"
            )

        if "BalanceCategory" in customer.index:
            st.write(
                f"**Balance Category:** {customer['BalanceCategory']}"
            )
