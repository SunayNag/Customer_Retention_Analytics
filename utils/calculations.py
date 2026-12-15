import numpy as np
import pandas as pd

def build_analysis_data(source: pd.DataFrame) -> pd.DataFrame:
    """Reproduce the feature engineering and classifications in Analysis.ipynb."""
    df = source.copy()

    # Engagement Classification: preserve notebook condition order and labels.
    conditions = [
        (df["IsActiveMember"] == 1) & (df["NumOfProducts"] == 1),
        (df["IsActiveMember"] == 1) & (df["Exited"] == 0),
        (df["IsActiveMember"] == 0) & (df["Exited"] == 1),
        (df["IsActiveMember"] == 0) & (df["Balance"] > df["Balance"].quantile(0.75)),
    ]
    tags = ["ActiveLowProduct", "ActiveEngaged", "InactiveDisengaged", "InactiveHighBalance"]
    df["EngagementStatus"] = np.select(conditions, tags, default="Others")

    # Balance categories: same cut points and labels as the notebook.
    df["BalanceCategory"] = pd.cut(
        df["Balance"],
        bins=[-1, 0, 50000, 100000, 150000, 200000, float("inf")],
        labels=["Zero", "Low", "Lower-Middle", "Medium", "Upper-Middle", "High"],
    )

    # Salary-balance mismatch: preserve notebook thresholds and condition order.
    conditions = [
        (df["EstimatedSalary"] > df["Balance"]) & ((df["EstimatedSalary"] - df["Balance"]) > 50000),
        (df["EstimatedSalary"] > df["Balance"]) & ((df["EstimatedSalary"] - df["Balance"]) < 50000),
        (df["EstimatedSalary"] < df["Balance"]) & ((df["Balance"] - df["EstimatedSalary"]) > 50000),
        (df["EstimatedSalary"] < df["Balance"]) & ((df["Balance"] - df["EstimatedSalary"]) < 50000),
    ]
    df["diff"] = np.select(
        conditions,
        [
            "Balance significantly lower than Salary",
            "Balance slightly lower than Salary",
            "Balance significantly higher than Salary",
            "Balance slightly higher than Salary",
        ],
        default="Same Balance Same Salary",
    )

    # Preserve the notebook's exact High-Risk Premium condition.
    df["High-Risk Premium"] = np.where(
        (df["Balance"] > df["Balance"].quantile(0.75))
        & (df["IsActiveMember"] == 1)
        & (df["Exited"] == 0),
        1, 0
    )

    df["StickyCustomers"] = np.where(
        (df["NumOfProducts"] > 1)
        & (df["IsActiveMember"] == 1)
        & (df["Exited"] == 0),
        1, 0
    )

    # Engagement level classification: same conditions and order as notebook.
    conditions = [
        (df["IsActiveMember"] == 0),
        (df["IsActiveMember"] == 1) & (df["NumOfProducts"] == 1),
        (df["IsActiveMember"] == 1) & (df["NumOfProducts"] >= 2),
    ]
    df["EngagementLevel"] = np.select(
        conditions,
        ["Disengaged", "Moderately Engaged", "Highly Engaged"],
        default="Others",
    )

    # CEPS: retain notebook formula exactly.
    df["CEPS"] = (
        (df["IsActiveMember"] == 1).astype(int)
        + (df["NumOfProducts"] == 1).astype(int)
        + (df["NumOfProducts"] > 1).astype(int) * 2
    ) * (df["Exited"] == 0)

    return df


def calculate_kpis(df: pd.DataFrame) -> dict:
    total = len(df)
    retained = int((df["Exited"] == 0).sum())
    exited = int((df["Exited"] == 1).sum())
    active = int((df["IsActiveMember"] == 1).sum())

    active_retained = int(((df["Exited"] == 0) & (df["IsActiveMember"] == 1)).sum())
    inactive_retained = int(((df["Exited"] == 0) & (df["IsActiveMember"] == 0)).sum())
    arr = active_retained / total * 100
    irr = inactive_retained / total * 100
    err = arr - irr

    high_balance = int(((df["Balance"] > df["Balance"].quantile(0.75)) & (df["Exited"] == 0)).sum())
    high_balance_inactive = int((
        (df["Balance"] > df["Balance"].quantile(0.75))
        & (df["IsActiveMember"] == 0)
        & (df["Exited"] == 0)
    ).sum())
    hbdr = high_balance_inactive / high_balance * 100 if high_balance else 0

    cc_owners = df[df["HasCrCard"] == 1]
    non_cc = df[df["HasCrCard"] == 0]
    ccp = (cc_owners["Exited"] == 0).mean() * 100 if len(cc_owners) else 0
    nccp = (non_cc["Exited"] == 0).mean() * 100 if len(non_cc) else 0

    return {
        "total_customers": total,
        "retained": retained,
        "exited": exited,
        "retention_rate": retained / total * 100 if total else 0,
        "churn_rate": exited / total * 100 if total else 0,
        "active_customers": active,
        "err": err,
        "hbdr": hbdr,
        "ccss": ccp - nccp,
        "sticky_share": df["StickyCustomers"].mean() * 100 if total else 0,
        "high_balance_retained": high_balance,
        "high_balance_inactive_retained": high_balance_inactive,
    }
