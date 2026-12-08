import math

import pandas as pd

UPLIFT = {
    "heavy_rain": {"rainwear": 2.0, "health": 1.3, "beverage": 0.8},
    "heatwave": {"beverage": 1.6, "health": 1.4},
}
Z = 1.65  # about 95% service level


def demand_multiplier(category: str, risks: list[str]) -> float:
    result = 1.0
    for risk in risks:
        result *= UPLIFT.get(risk, {}).get(category, 1.0)
    return result


def reorder_plan(inventory: list[dict], sales: list[dict], risks: list[str], horizon_days: int = 7) -> pd.DataFrame:
    inv = pd.DataFrame(inventory)
    stats = pd.DataFrame(sales).groupby("sku")["units"].agg(["mean", "std"]).fillna(0)
    df = inv.join(stats, on="sku").fillna({"mean": 0, "std": 0})

    df["multiplier"] = [demand_multiplier(c, risks) for c in df["category"]]
    df["daily_demand"] = df["mean"] * df["multiplier"]
    df["safety_stock"] = (Z * df["std"] * df["lead_time_days"] ** 0.5).apply(math.ceil)
    need = df["daily_demand"] * (df["lead_time_days"] + horizon_days) + df["safety_stock"]
    df["order_qty"] = (need - df["on_hand"] - df["on_order"]).clip(lower=0).apply(math.ceil)
    df["days_of_cover"] = ((df["on_hand"] + df["on_order"]) / df["daily_demand"].where(df["daily_demand"] > 0)).fillna(999).round(1)
    df["low_stock"] = df["days_of_cover"] < df["lead_time_days"]
    df["order_cost"] = df["order_qty"] * df["unit_cost"]
    return df.round({"daily_demand": 1})


def apply_budget(plan: pd.DataFrame, budget: float) -> tuple[pd.DataFrame, dict]:
    """Give money to the items that will run out first."""
    df = plan.sort_values("days_of_cover").reset_index(drop=True)
    left = budget
    approved = []
    for row in df.itertuples():
        qty = min(row.order_qty, int(max(left, 0) // row.unit_cost))
        approved.append(qty)
        left -= qty * row.unit_cost
    df["approved_qty"] = approved
    df["approved_cost"] = df["approved_qty"] * df["unit_cost"]
    df["status"] = [
        "ok" if o == 0 else "approved" if a == o else "partial" if a > 0 else "deferred"
        for o, a in zip(df["order_qty"], df["approved_qty"])]
    summary = {
        "budget_available": float(budget),
        "required": float(df["order_cost"].sum()),
        "approved": float(df["approved_cost"].sum()),
        "budget_exceeded": bool(df["order_cost"].sum() > budget),
    }
    return df, summary