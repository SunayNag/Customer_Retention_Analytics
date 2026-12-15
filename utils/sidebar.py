import streamlit as st

def renderSidebar():

    st.markdown("""
        <style>
        [data-testid="stSidebarNav"]{
        display:none;
        }
        
        [data-testid="stSidebar"]{
        background-color: #0D1425;
        border-right: 1px solid #263249;
        }
        
        [data-testid="stSidebar"] > div:fist-child{
        padding-top: 1.5rem;
        }
        
        [data-testid="stSidebar"] .block-container{
        padding-top: 1rem;
        }
        </style>
    """,unsafe_allow_html=True)

    with st.sidebar:

        st.markdown("""
            <div style="padding: 10px 5px 25px 5px;">
                <h2 style="color:#E5E7EB; margin:0;">
                    🏦European Bank
                </h2>
                <p style="color:#8492A6; font-size:12px;">
                    CUSTOMER INTELLIGENCE
                </p>
            </div>
        """,unsafe_allow_html=True)

        st.divider()

        st.markdown(
            "<p style='color:#8492A6; font-size:11px;'>"
            "WORKSPACE</p>",
            unsafe_allow_html=True
        )

        st.page_link(
            "app.py",
            label="Overview",
            icon=":material/dashboard:"
        )

        st.page_link(
            "pages/1_Engagement_Analysis.py",
            label="Engagement Analysis",
            icon=":material/groups:"
        )

        st.page_link(
            "pages/2_Product_Analysis.py",
            label="Product Analysis",
            icon=":material/category:"
        )

        st.page_link(
            "pages/3_Premium_Customer_Analysis.py",
            label="Premium Customers",
            icon=":material/diamond:"
        )

        st.page_link(
            "pages/4_Customer_Explorer.py",
            label="Customer Explorer",
            icon=":material/search:"
        )

        st.divider()

        st.markdown("""
            <div style="
                position:fixed;
                bottom:25px;
                color: #64748B;
                font-size: 11px;
            ">
                European Bank Analytics<br>
                Customer Retention Project
            </div>
        """,unsafe_allow_html=True)