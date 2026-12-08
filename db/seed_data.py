import random
import sqlite3
from datetime import date, timedelta

from config import BASE_DIR, DB_PATH
from tools.vector_tools import build_index

VENDORS = [("V1", "Monsoon Supplies", 5), ("V2", "FreshBev Traders", 3), ("V3", "MediCare Distributors", 7)]

# sku, name, category, region, on_hand, on_order, unit_cost, vendor, avg_daily_sales
PRODUCTS = [
    ("SKU001", "Umbrella", "rainwear", "Mumbai", 40, 0, 180.0, "V1", 8),
    ("SKU002", "Raincoat", "rainwear", "Mumbai", 25, 0, 350.0, "V1", 5),
    ("SKU003", "ORS Sachets", "health", "Mumbai", 300, 0, 12.0, "V3", 15),
    ("SKU004", "Cold Drink Crate", "beverage", "Mumbai", 200, 0, 420.0, "V2", 6),
    ("SKU005", "Umbrella XL", "rainwear", "Chennai", 30, 10, 220.0, "V1", 6),
    ("SKU006", "Mosquito Repellent", "health", "Chennai", 50, 0, 95.0, "V3", 9),
    ("SKU007", "Cold Drink Crate", "beverage", "Delhi", 35, 0, 420.0, "V2", 10),
    ("SKU008", "ORS Sachets", "health", "Delhi", 90, 0, 12.0, "V3", 14),
]

FINANCE = [("Mumbai", 60000, 45000), ("Chennai", 80000, 20000), ("Delhi", 90000, 30000)]

NOTES = [
    {"text": "Monsoon Supplies: umbrella and raincoat lead time stretches by 2 days during heavy rain.",
     "type": "vendor_note", "region": "Mumbai", "vendor_id": "V1"},
    {"text": "Mumbai advisory: heavy rainfall causes waterlogging, order rainwear early.",
     "type": "climate_advisory", "region": "Mumbai", "vendor_id": ""},
    {"text": "Chennai advisory: northeast monsoon raises demand for umbrellas and mosquito repellent.",
     "type": "climate_advisory", "region": "Chennai", "vendor_id": ""},
    {"text": "FreshBev Traders offers 5 percent discount on orders above 100 beverage crates.",
     "type": "vendor_note", "region": "Delhi", "vendor_id": "V2"},
    {"text": "Delhi advisory: heatwaves sharply increase demand for cold drinks and ORS.",
     "type": "climate_advisory", "region": "Delhi", "vendor_id": ""},
]


def seed():
    random.seed(42)
    conn = sqlite3.connect(DB_PATH)
    conn.executescript((BASE_DIR / "db" / "schema.sql").read_text(encoding="utf-8"))
    conn.executemany("INSERT INTO vendors VALUES (?,?,?)", VENDORS)
    conn.executemany("INSERT INTO inventory VALUES (?,?,?,?,?,?,?,?)", [p[:8] for p in PRODUCTS])
    conn.executemany("INSERT INTO finance VALUES (?,?,?)", FINANCE)
    today = date.today()
    for p in PRODUCTS:
        for d in range(1, 61):
            units = max(0, p[8] + random.randint(-2, 2))
            conn.execute("INSERT INTO sales_history (sku, sale_date, units) VALUES (?,?,?)",
                         (p[0], (today - timedelta(days=d)).isoformat(), units))
    conn.commit()
    conn.close()
    print("SQLite ready:", DB_PATH.name)
    print("FAISS ready, embeddings used:", build_index(NOTES))


if __name__ == "__main__":
    seed()