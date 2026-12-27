"""Validation of the prediction.

1. A known neighbourhood must land at its own position.
2. Leave-one-out: remove a neighbourhood, redo the analysis, project it back.
3. Three example cases: typical, borderline, unusual.

Run from the repository root:
    python src/validation.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from scipy.optimize import linear_sum_assignment

import analysis
import predict

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "validation_report.md"

EXAMPLES = {
    "Typical (road-accident area)": {
        "Theft": 30, "Burglary": 10, "Assault": 15, "Road accident": 55, "Fire": 6, "Vandalism": 9},
    "Borderline (close to the average profile)": {
        "Theft": 27, "Burglary": 14, "Assault": 17, "Road accident": 20, "Fire": 12, "Vandalism": 10},
    "Unusual (almost only vandalism, few incidents)": {
        "Theft": 2, "Burglary": 1, "Assault": 1, "Road accident": 0, "Fire": 3, "Vandalism": 40},
}


def known_cases(N, model):
    lines, ok = [], 0
    for i, name in enumerate(N.index):
        res = predict.predict(N.loc[name].to_dict(), model)
        diff = np.abs(np.array(res["coordinates"]) - model["F"][i]).max()
        self_nearest = res["nearest_neighbourhoods"][0]["neighbourhood"] == name
        ok += int(self_nearest and diff < 1e-3)
    lines.append(f"{ok}/{len(N)} known neighbourhoods are projected onto their own position "
                 "(coordinates identical, nearest neighbourhood = itself).")
    return lines


def align(G_full, G_loo):
    """Match axes (order and sign) of a leave-one-out analysis to the full analysis."""
    M = G_full.T @ G_loo
    rows, cols = linear_sum_assignment(-np.abs(M))
    perm = np.zeros(len(rows), dtype=int)
    sign = np.ones(len(rows))
    for a, b in zip(rows, cols):
        perm[a], sign[a] = b, np.sign(M[a, b]) or 1.0
    return perm, sign


def leave_one_out(N, model):
    k = model["n_axes"]
    full_F = model["F"]
    scale = np.mean([np.linalg.norm(full_F[i, :k] - full_F[j, :k])
                     for i in range(len(N)) for j in range(i)])
    rows, agree_top, agree_nn, dists = [], 0, 0, []
    for i, name in enumerate(N.index):
        loo = analysis.correspondence_analysis(N.drop(index=name))
        loo_model = {key: loo[key] for key in ["row_names", "col_names", "r", "c", "sv", "eig", "n_axes", "F", "G"]}
        res = predict.predict(N.loc[name].to_dict(), loo_model)
        true_top = predict.predict(N.loc[name].to_dict(), model)["top_over_represented"][0]["incident"]
        pred_top = res["top_over_represented"][0]["incident"]

        perm, sign = align(model["G"], loo["G"])
        coords = np.array(res["coordinates"])[perm] * sign
        dist = float(np.linalg.norm(coords[:k] - full_F[i, :k]))
        d_full = np.linalg.norm(full_F[:, :k] - full_F[i, :k], axis=1)
        d_full[i] = np.inf
        true_nn = N.index[int(np.argmin(d_full))]
        pred_nn = res["nearest_neighbourhoods"][0]["neighbourhood"]

        agree_top += int(pred_top == true_top)
        agree_nn += int(pred_nn == true_nn)
        dists.append(dist)
        rows.append(f"| {name} | {true_top} | {pred_top} | {true_nn} | {pred_nn} | {dist:.3f} |")
    head = ["| Left-out neighbourhood | Top incident (full model) | Top incident (LOO) | "
            "Nearest (full map) | Nearest (LOO map) | Distance to true position |",
            "|---|---|---|---|---|---|"]
    n = len(N)
    summary = [
        f"Same most over-represented incident type: {agree_top}/{n}.",
        f"Same nearest neighbourhood: {agree_nn}/{n}.",
        f"Mean distance between the projected and the true position: {np.mean(dists):.3f} "
        f"(average distance between two neighbourhoods on the map: {scale:.3f}).",
    ]
    return head + rows, summary


def examples(model):
    out = []
    for title, counts in EXAMPLES.items():
        r = predict.predict(counts, model)
        out += [f"### {title}", f"Input: {counts}", "",
                f"- Prediction: **{r['prediction']}**",
                f"- Coordinates (axes 1-3): {r['coordinates'][:3]}",
                f"- Standardised residuals: {r['std_residuals']}",
                f"- Closest neighbourhoods: {[n['neighbourhood'] for n in r['nearest_neighbourhoods']]}",
                f"- Explanation: {r['explanation']}",
                f"- Warnings: {r['warnings'] or 'none'}", ""]
    return out


def main():
    N = analysis.load_table()
    model = predict.load_model()
    loo_table, loo_summary = leave_one_out(N, model)
    lines = ["# Validation report", "", "## 1. Known neighbourhoods", *known_cases(N, model), "",
             "## 2. Leave-one-out", "", *loo_summary, "", *loo_table, "",
             "## 3. Example cases", "", *examples(model)]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSaved to {REPORT}")


if __name__ == "__main__":
    main()
