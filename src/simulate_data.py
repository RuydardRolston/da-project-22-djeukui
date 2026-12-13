"""Simulate a contingency table: neighbourhoods x incident types.

DATA ARE SIMULATED (fixed seed). Neighbourhood names are used only to make the
case realistic; the counts are NOT official statistics.

Run from the repository root:
    python src/simulate_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42

INCIDENT_TYPES = ["Theft", "Burglary", "Assault", "Road accident", "Fire", "Vandalism"]

# neighbourhood: (expected total incidents, relative weights per incident type)
# Weights follow the order of INCIDENT_TYPES and sum to 1.
NEIGHBOURHOODS = {
    "Bastos":      (90,  [0.15, 0.40, 0.05, 0.15, 0.05, 0.20]),  # residential, wealthy
    "Nlongkak":    (120, [0.20, 0.30, 0.10, 0.20, 0.05, 0.15]),
    "Mokolo":      (220, [0.45, 0.10, 0.20, 0.10, 0.05, 0.10]),  # big market
    "Mvog-Mbi":    (160, [0.35, 0.10, 0.25, 0.10, 0.10, 0.10]),
    "Briqueterie": (140, [0.40, 0.10, 0.20, 0.15, 0.05, 0.10]),
    "Mvan":        (130, [0.15, 0.05, 0.10, 0.55, 0.05, 0.10]),  # major road junction
    "Mendong":     (110, [0.15, 0.10, 0.15, 0.40, 0.10, 0.10]),
    "Nkolbisson":  (80,  [0.10, 0.10, 0.15, 0.45, 0.10, 0.10]),
    "Biyem-Assi":  (150, [0.25, 0.15, 0.15, 0.25, 0.10, 0.10]),
    "Melen":       (140, [0.20, 0.10, 0.20, 0.10, 0.30, 0.10]),  # dense housing
    "Essos":       (130, [0.25, 0.10, 0.20, 0.10, 0.25, 0.10]),
    "Ekounou":     (100, [0.15, 0.10, 0.20, 0.15, 0.30, 0.10]),
}


def simulate(seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = {}
    for name, (total, weights) in NEIGHBOURHOODS.items():
        rows[name] = rng.poisson(total * np.array(weights))
    return pd.DataFrame.from_dict(rows, orient="index", columns=INCIDENT_TYPES).rename_axis(
        "Neighbourhood"
    )


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "data" / "incidents.csv"
    out.parent.mkdir(exist_ok=True)
    table = simulate()
    table.to_csv(out)
    print(table)
    print("\nGrand total:", int(table.values.sum()))
    print("Smallest row total:", int(table.sum(axis=1).min()))
    print("Smallest column total:", int(table.sum(axis=0).min()))
    print("Saved to", out)
