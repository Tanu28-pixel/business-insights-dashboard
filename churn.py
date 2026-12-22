import sqlite3
import numpy as np
import pandas as pd
from kpis import DB_PATH

def build_features(df, as_of):
    g = df[df["invoice_date"] < as_of].groupby("customer_id")
    return pd.DataFrame({
        "recency": (as_of - g["invoice_date"].max()).dt.days,
        "frequency": g["invoice"].nunique(),
        "monetary": g["revenue"].sum(),
        "tenure": (as_of - g["invoice_date"].min()).dt.days,
    })

def train(X, y):
    logs = np.log1p(X.to_numpy(dtype=float))
    mean, std = logs.mean(axis=0), logs.std(axis=0) + 1e-9
    A = np.column_stack([np.ones(len(logs)), (logs - mean) / std])
    w = np.zeros(A.shape[1])
    penalty = np.r_[0, np.ones(A.shape[1] - 1)]  # keeps weights small
    for _ in range(25):  # Newton's method
        p = 1 / (1 + np.exp(-A @ w))
        gradient = A.T @ (p - y) + penalty * w
        hessian = (A * (p * (1 - p))[:, None]).T @ A + np.diag(penalty)
        w -= np.linalg.solve(hessian, gradient)
    return w, mean, std

def predict(model, X):
    w, mean, std = model
    Z = (np.log1p(X.to_numpy(dtype=float)) - mean) / std
    return 1 / (1 + np.exp(-(w[0] + Z @ w[1:])))

def auc_score(y, score):
    ranks = pd.Series(np.asarray(score)).rank().to_numpy()
    pos = y.sum()
    neg = len(y) - pos
    return (ranks[y == 1].sum() - pos * (pos + 1) / 2) / (pos * neg)

def churn_risk(db_path=DB_PATH, days=90):
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql(
            "SELECT customer_id, invoice, invoice_date, revenue FROM sales "
            "WHERE customer_id IS NOT NULL", conn, parse_dates=["invoice_date"])
    if df.empty:
        return None

    end = df["invoice_date"].max()
    cutoff = end - pd.Timedelta(days=days)
    X = build_features(df, cutoff)
    active = df.loc[df["invoice_date"] >= cutoff, "customer_id"].unique()
    y = (~X.index.isin(active)).astype(int)  # 1 = did not buy again
    if min((y == 0).sum(), (y == 1).sum()) < 20:
        return None  # not enough data to train

    # Hold out 25% of customers for testing
    test = np.random.default_rng(42).random(len(X)) < 0.25
    model = train(X[~test], y[~test])
    auc = auc_score(y[test], predict(model, X[test]))
    baseline = auc_score(y[test], X.loc[test, "recency"])

    # Score every customer as of today
    model = train(X, y)
    current = build_features(df, end + pd.Timedelta(days=1))
    risk = predict(model, current)

    return {
        "model_auc": round(float(auc), 3),
        "baseline_auc": round(float(baseline), 3),
        "customers_scored": len(current),
        "high_risk": int((risk >= 0.7).sum()),
    }

if __name__ == "__main__":
    print(churn_risk())