"""Axis 2 Work conditions"""
from src.logic.common import crosstab_shares, share_table
from src.population import ORG_SIZE_ORDER, SETTING_ORDER

def setting_distribution(df):
    """Share of each work setting (remote, hybrid, in-person…)."""
    return share_table(df, "setting", order=SETTING_ORDER)

def org_size_distribution(df):
    return share_table(df, "org_size", order=ORG_SIZE_ORDER)

def industry_distribution(df, k=12):
    return share_table(df, "Industry").head(k)

def esn_share(df):
    """Share of respondents working in an IT services company (ESN), among those who gave their industry."""
    answered = df["is_esn"].dropna()
    return {"n_esn": int(answered.sum()), "n_answered": len(answered), "share": answered.mean()}

def setting_by_org_size(df):
    """Work setting within each organisation size (rows add up to 100%)."""
    return crosstab_shares(df, "org_size", "setting")

def setting_esn_vs_others(df):
    """Work setting of ESN respondents compared with the other industries."""
    data = df.dropna(subset=["is_esn"]).assign(group=lambda d: d["is_esn"].map({True: "ESN", False: "Other industries"}))
    return crosstab_shares(data, "group", "setting")
