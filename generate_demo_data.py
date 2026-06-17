"""
GÉNÉRATEUR DE DONNÉES DE DÉMONSTRATION
=======================================

Crée un fichier Excel synthétique (`demo_data.xlsx`) reproduisant la structure
d'un export de transactions cargo, SANS aucune donnée client réelle.

Les clients fictifs sont répartis en profils distincts (VIP, réguliers,
occasionnels, inactifs) pour que la segmentation RFM + K-Means produise des
clusters interprétables sur des données entièrement artificielles.

Usage:
    python generate_demo_data.py            # -> demo_data.xlsx (≈ 1500 lignes)
    python generate_demo_data.py 300        # 300 clients fictifs

Puis pointer INPUT_FILE (config) sur demo_data.xlsx et lancer run_all.py.
"""

import sys
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

RANDOM_STATE = 42
OUTPUT_FILE = "demo_data.xlsx"

# Profils de clients : (poids dans la population, [min,max] commandes,
#   prix moyen/commande, [min,max] récence en jours depuis aujourd'hui)
PROFILES = {
    "VIP":          dict(share=0.10, orders=(15, 40), price=(1800, 4000), recency=(0, 10)),
    "Regular":      dict(share=0.30, orders=(6, 15),  price=(700, 1800),  recency=(0, 25)),
    "Occasional":   dict(share=0.40, orders=(2, 6),   price=(250, 800),   recency=(10, 90)),
    "Inactive":     dict(share=0.20, orders=(1, 3),   price=(150, 600),   recency=(90, 300)),
}

ITEM_TYPES = [
    "Electronics", "Textiles", "Auto Parts", "Furniture", "Cosmetics",
    "Footwear", "Hardware", "Kitchenware", "Toys", "Building Materials",
]


def _fake_name(i: int, rng) -> str:
    prefixes = ["GLOBAL", "ATLAS", "SAHEL", "DELTA", "ORION", "PRIME", "UNITY",
                "HORIZON", "MERIDIAN", "BAOBAB", "LAGUNE", "SAVANE"]
    suffixes = ["TRADING", "IMPORTS", "LOGISTICS", "ENTERPRISE", "& CO",
                "DISTRIBUTION", "GROUP", "SARL", "NEGOCE", "CARGO"]
    return f"{rng.choice(prefixes)} {rng.choice(suffixes)} {i:04d}"


def generate(n_customers: int = 250) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_STATE)
    today = datetime(2026, 2, 14)  # fixed reference date for reproducibility
    rows = []
    book = 10000

    # assign each customer a profile by share
    profile_names = list(PROFILES.keys())
    shares = np.array([PROFILES[p]["share"] for p in profile_names])
    shares = shares / shares.sum()

    for i in range(1, n_customers + 1):
        profile = rng.choice(profile_names, p=shares)
        cfg = PROFILES[profile]
        name = _fake_name(i, rng)

        n_orders = int(rng.integers(cfg["orders"][0], cfg["orders"][1] + 1))
        last_gap = int(rng.integers(cfg["recency"][0], cfg["recency"][1] + 1))
        last_order = today - timedelta(days=last_gap)
        # spread previous orders over a tenure window
        tenure = int(rng.integers(30, 365))
        order_gaps = sorted(rng.integers(0, tenure + 1, size=n_orders), reverse=True)

        base_price = cfg["price"]
        for g in order_gaps:
            d = last_order - timedelta(days=int(g))
            price = float(rng.normal((base_price[0] + base_price[1]) / 2,
                                     (base_price[1] - base_price[0]) / 5))
            price = max(80.0, round(price, 2))
            cbm = max(0.1, round(price / float(rng.uniform(120, 320)), 2))
            weight = round(cbm * float(rng.uniform(80, 260)), 1)
            pieces = int(max(1, rng.poisson(cbm * 8)))
            book += 1
            rows.append({
                "DATE": d.strftime("%d/%m/%Y"),
                "CUSTOMER NAME": name,
                "BOOK Number": f"BK{book}",
                "TOTAL Price": price,
                "CBM": cbm,
                "WEIGHT": weight,
                "PIECES": pieces,
                "ITEMS": rng.choice(ITEM_TYPES),
                "LOADING DATE": (d + timedelta(days=int(rng.integers(2, 12)))).strftime("%d/%m/%Y"),
                "_PROFILE": profile,  # ground-truth label (for reference only)
            })

    df = pd.DataFrame(rows).sample(frac=1, random_state=RANDOM_STATE).reset_index(drop=True)
    return df


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 250
    df = generate(n)
    # keep the ground-truth profile in a separate sheet, not in the main data
    with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as xl:
        df.drop(columns=["_PROFILE"]).to_excel(xl, sheet_name="transactions", index=False)
        (df[["CUSTOMER NAME", "_PROFILE"]].drop_duplicates()
            .rename(columns={"_PROFILE": "TRUE_PROFILE"})
            .to_excel(xl, sheet_name="ground_truth", index=False))

    print(f"✅ {len(df):,} transactions synthétiques générées pour {df['CUSTOMER NAME'].nunique()} clients")
    print(f"   Fichier: {OUTPUT_FILE}")
    print(f"   Période: {df['DATE'].min()} → {df['DATE'].max()}")
    print("   Pointez INPUT_FILE sur ce fichier puis lancez run_all.py")


if __name__ == "__main__":
    main()
