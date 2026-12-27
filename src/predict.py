"""Prediction for a new neighbourhood: projection as a supplementary row.

The saved model (models/ca_model.joblib) is loaded from disk; nothing is
recomputed at each request.
"""
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.family"] = "DejaVu Sans"

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "ca_model.joblib"
SIGNIFICANT = 1.96  # |standardised residual| above this = clearly over/under-represented


def load_model(path=MODEL_PATH) -> dict:
    if not Path(path).exists():
        raise FileNotFoundError("Model file not found. Run first: python src/analysis.py")
    return joblib.load(path)


def validate_input(counts, model: dict) -> np.ndarray:
    """Check the input and return the counts as a float array (model column order)."""
    cols = model["col_names"]
    if not isinstance(counts, dict):
        raise ValueError("Input must be a dictionary {incident type: count}.")
    unknown = [k for k in counts if k not in cols]
    if unknown:
        raise ValueError(f"Unknown incident type(s): {unknown}. Expected: {cols}.")
    missing = [c for c in cols if counts.get(c) is None]
    if missing:
        raise ValueError(f"Missing value(s) for: {missing}.")
    values = []
    for c in cols:
        v = counts[c]
        if isinstance(v, bool) or not isinstance(v, (int, float, np.integer, np.floating)):
            raise ValueError(f"'{c}' must be a number, got {v!r}.")
        if not np.isfinite(v):
            raise ValueError(f"'{c}' must be a finite number.")
        if v < 0:
            raise ValueError(f"'{c}' cannot be negative (got {v}).")
        values.append(float(v))
    if sum(values) == 0:
        raise ValueError("All counts are zero: enter at least one incident.")
    return np.array(values)


def predict(counts: dict, model: dict | None = None) -> dict:
    """Project a new neighbourhood on the factorial map and describe its profile.

    `counts` can be counts or percentages per incident type. If percentages are
    given, the total is 100 and the residuals are computed with that total.
    """
    model = model or load_model()
    x = validate_input(counts, model)
    cols, c, G, sv, F = model["col_names"], model["c"], model["G"], model["sv"], model["F"]
    k = model["n_axes"]

    total = x.sum()
    profile = x / total
    coords = (profile @ G) / sv                      # transition formula
    expected = total * c
    resid = (x - expected) / np.sqrt(expected)       # standardised residuals

    order = np.argsort(-resid)
    top = [
        {
            "incident": cols[i],
            "std_residual": round(float(resid[i]), 2),
            "share_pct": round(float(profile[i] * 100), 1),
            "average_share_pct": round(float(c[i] * 100), 1),
        }
        for i in order[:2]
    ]
    dist = np.linalg.norm(F[:, :k] - coords[:k], axis=1)
    nearest = [
        {"neighbourhood": model["row_names"][i], "distance": round(float(dist[i]), 3)}
        for i in np.argsort(dist)[:3]
    ]
    cos2_12 = float((coords[:2] ** 2).sum() / (coords**2).sum()) if (coords**2).sum() > 0 else 1.0

    if top[0]["std_residual"] >= SIGNIFICANT:
        prediction = top[0]["incident"]
        explanation = (
            f"{top[0]['incident']} is clearly over-represented: {top[0]['share_pct']}% of "
            f"incidents versus {top[0]['average_share_pct']}% on average "
            f"(standardised residual {top[0]['std_residual']:+.2f}). "
            f"Closest known neighbourhood: {nearest[0]['neighbourhood']}."
        )
    else:
        prediction = "No significant over-represented incident type"
        explanation = (
            "The profile is close to the average profile: no standardised residual "
            f"reaches {SIGNIFICANT}. Closest known neighbourhood: {nearest[0]['neighbourhood']}."
        )

    warnings = []
    if total < 30:
        warnings.append("Very few incidents (total < 30): residuals and position are unstable.")
    if (coords**2).sum() > 0.02 and cos2_12 < 0.5:  # near the centre, quality is meaningless
        warnings.append("Poorly represented on axes 1-2 (quality < 0.5): read the map with care.")

    return {
        "prediction": prediction,
        "coordinates": [round(float(v), 4) for v in coords],
        "quality_axes_1_2": round(cos2_12, 3),
        "top_over_represented": top,
        "std_residuals": {cols[i]: round(float(resid[i]), 2) for i in range(len(cols))},
        "nearest_neighbourhoods": nearest,
        "total_incidents": float(total),
        "explanation": explanation,
        "warnings": warnings,
    }


def plot_case(result: dict, model: dict, path=None):
    """Factorial map (axes 1-2) with the new neighbourhood drawn as a star."""
    F, G = model["F"], model["G"]
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(F[:, 0], F[:, 1], c="tab:blue", label="Known neighbourhoods")
    ax.scatter(G[:, 0], G[:, 1], c="tab:red", marker="^", s=70, label="Incident types")
    for i, name in enumerate(model["row_names"]):
        ax.annotate(name, F[i, :2], color="tab:blue", fontsize=8, xytext=(3, 3),
                    textcoords="offset points")
    for j, name in enumerate(model["col_names"]):
        ax.annotate(name, G[j, :2], color="tab:red", fontsize=9, weight="bold",
                    xytext=(3, 3), textcoords="offset points")
    x, y = result["coordinates"][:2]
    ax.scatter([x], [y], c="gold", edgecolors="black", marker="*", s=350, zorder=5,
               label="New neighbourhood")
    ax.axhline(0, color="grey", lw=0.8)
    ax.axvline(0, color="grey", lw=0.8)
    ax.set_xlabel("Axis 1")
    ax.set_ylabel("Axis 2")
    ax.legend(fontsize=8)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig
