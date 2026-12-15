import streamlit as st
def apply_chart_theme(fig, height=400):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#DCE6F2", family="Arial"),
        margin=dict(l=20, r=20, t=45, b=20),
        legend_title_text="",
        hoverlabel=dict(bgcolor="#17243A", font_color="#F8FAFC"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="rgba(148,163,184,0.15)", zeroline=False)
    return fig

def metric_card(label, value, help_text=None):
    import streamlit as st
    st.metric(label, value, help=help_text)

def rendeKPICard(title,value,subtitle,icon,accent):

    st.html(f"""
        <div style="
            background-color: #151D2E;
            border: 1px solid #26354D;
            border-left: 3px solid {accent};
            border-radius: 8px;
            padding: 14px 16px;
            min-height: 105px;
            font-family: sans-serif;
        ">

            <div style="
                display: flex;
                justify-content: space-between;
                align-items: center;
            ">
                <span style="
                    color: #94A3B8;
                    font-size: 11px;
                    font-weight: 600;
                    letter-spacing: 0.5px;
                ">
                    {title.upper()}
                </span>

                <span style="font-size: 17px;">
                    {icon}
                </span>
            </div>

            <div style="
                color: #F8FAFC;
                font-size: 27px;
                font-weight: 650;
                margin-top: 10px;
            ">
                {value}
            </div>

            <div style="
                color: #8492A6;
                font-size: 11px;
                margin-top: 3px;
            ">
                {subtitle}
            </div>

        </div>
    """)