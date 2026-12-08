from tools import math_tools, sql_tools, vector_tools, weather_tools

REGION = "Mumbai"
inventory = sql_tools.get_inventory(REGION)
sales = sql_tools.get_sales(REGION)
budget = sql_tools.get_budget(REGION)
weather = weather_tools.get_forecast(REGION)

print("WEATHER:", weather)
print("\nNOTES:")
for note in vector_tools.search_notes("heavy rain umbrella", REGION):
    print(" -", note["text"])

plan = math_tools.reorder_plan(inventory, sales, weather["risks"])
plan, summary = math_tools.apply_budget(plan, budget)
cols = ["sku", "name", "on_hand", "daily_demand", "days_of_cover", "order_qty", "approved_qty", "approved_cost", "status"]
print("\n" + plan[cols].to_string(index=False))
print("\nBUDGET:", summary)

assert summary["approved"] <= budget
print("\nMILESTONE 1 PASSED")