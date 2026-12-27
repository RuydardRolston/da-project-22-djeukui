"""Correspondence Analysis (AFC) of neighbourhoods x incident types.

Computed step by step with numpy (SVD), following the course:
contingency table -> profiles -> chi-square / Cramer's V -> eigenvalues and
inertia -> coordinates, contributions, quality of representation -> maps.

Run from the repository root:
    python src/analysis.py
"""
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")  # save figures to files, no window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

from preparation import load_and_prepare

plt.rcParams["font.family"] = "DejaVu Sans"  # font shipped with matplotlib

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "incidents.csv"
MODEL_PATH = ROOT / "models" / "ca_model.joblib"
FIG_DIR = ROOT / "reports" / "figures"
TABLE_DIR = ROOT / "reports" / "tables"


# ---------------------------------------------------------------- tables
def load_table(path=DATA_PATH) -> pd.DataFrame:
    """Read, clean and check the contingency table (see preparation.py)."""
    return load_and_prepare(path)


def table_with_margins(N: pd.DataFrame) -> pd.DataFrame:
    """Contingency table with row totals, column totals and grand total."""
    out = N.copy()
    out["Total"] = out.sum(axis=1)
    out.loc["Total"] = out.sum(axis=0)
    return out


def row_profiles(N: pd.DataFrame) -> pd.DataFrame:
    """Row profiles (each row divided by its total) + the mean profile."""
    prof = N.div(N.sum(axis=1), axis=0)
    prof.loc["Mean profile"] = N.sum(axis=0) / N.values.sum()
    return prof


def column_profiles(N: pd.DataFrame) -> pd.DataFrame:
    """Column profiles (each column divided by its total) + the mean profile."""
    prof = N.div(N.sum(axis=0), axis=1)
    prof["Mean profile"] = N.sum(axis=1) / N.values.sum()
    return prof


# ------------------------------------------------------------ chi-square
def chi_square_test(N: pd.DataFrame) -> dict:
    """Chi-square test of independence, Cramer's V and standardised residuals."""
    chi2, p_value, dof, expected = chi2_contingency(N.values, correction=False)
    n = N.values.sum()
    v = np.sqrt(chi2 / (n * (min(N.shape) - 1)))
    expected = pd.DataFrame(expected, index=N.index, columns=N.columns)
    residuals = (N - expected) / np.sqrt(expected)
    return {
        "chi2": chi2,
        "p_value": p_value,
        "dof": dof,
        "n": int(n),
        "cramer_v": v,
        "total_inertia": chi2 / n,  # phi^2 = chi2 / n
        "expected": expected,
        "std_residuals": residuals,
    }


# ------------------------------------------------- correspondence analysis
def correspondence_analysis(N: pd.DataFrame) -> dict:
    """Full CA via SVD of the matrix of standardised residuals."""
    X = N.values.astype(float)
    n = X.sum()
    P = X / n                      # correspondence matrix
    r = P.sum(axis=1)              # row masses
    c = P.sum(axis=0)              # column masses

    S = (P - np.outer(r, c)) / np.sqrt(np.outer(r, c))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)

    k = min(X.shape) - 1           # number of non-trivial axes
    sv = sv[:k]
    eig = sv**2                    # eigenvalues = inertia of each axis
    axes = [f"Axis {i + 1}" for i in range(k)]

    # principal coordinates
    F = (U[:, :k] * sv) / np.sqrt(r)[:, None]        # rows
    G = (Vt.T[:, :k] * sv) / np.sqrt(c)[:, None]     # columns

    # contributions (%) and quality of representation (cos2)
    ctr_rows = 100 * r[:, None] * F**2 / eig
    ctr_cols = 100 * c[:, None] * G**2 / eig
    cos2_rows = F**2 / (F**2).sum(axis=1, keepdims=True)
    cos2_cols = G**2 / (G**2).sum(axis=1, keepdims=True)

    inertia = pd.DataFrame(
        {
            "Eigenvalue": eig,
            "Inertia (%)": 100 * eig / eig.sum(),
            "Cumulative (%)": 100 * eig.cumsum() / eig.sum(),
        },
        index=axes,
    )

    def df(a, index):
        return pd.DataFrame(a, index=index, columns=axes)

    return {
        "row_names": list(N.index),
        "col_names": list(N.columns),
        "r": r,
        "c": c,
        "sv": sv,
        "eig": eig,
        "total_inertia": eig.sum(),
        "inertia": inertia,
        "n_axes": int((eig > eig.mean()).sum()),  # eigenvalue > mean eigenvalue
        "F": F,
        "G": G,
        "row_coords": df(F, N.index),
        "col_coords": df(G, N.columns),
        "row_ctr": df(ctr_rows, N.index),
        "col_ctr": df(ctr_cols, N.columns),
        "row_cos2": df(cos2_rows, N.index),
        "col_cos2": df(cos2_cols, N.columns),
    }


def project_row(counts, model: dict) -> np.ndarray:
    """Transition formula: coordinates of a (supplementary) row from its counts."""
    counts = np.asarray(counts, dtype=float)
    profile = counts / counts.sum()
    return (profile @ model["G"]) / model["sv"]


# ------------------------------------------------------------------ figures
def plot_scree(model: dict, path: Path) -> None:
    eig = model["eig"]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(range(1, len(eig) + 1), eig, color="steelblue")
    ax.axhline(eig.mean(), color="red", linestyle="--", label="Mean eigenvalue")
    ax.set_xlabel("Axis")
    ax.set_ylabel("Eigenvalue (inertia)")
    ax.set_title("Scree plot")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_map(model: dict, path: Path, dims=(0, 1)) -> None:
    F, G = model["F"], model["G"]
    pct = model["inertia"]["Inertia (%)"].values
    d1, d2 = dims
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.scatter(F[:, d1], F[:, d2], c="tab:blue", label="Neighbourhoods")
    ax.scatter(G[:, d1], G[:, d2], c="tab:red", marker="^", s=80, label="Incident types")
    for i, name in enumerate(model["row_names"]):
        ax.annotate(name, (F[i, d1], F[i, d2]), color="tab:blue",
                    xytext=(4, 4), textcoords="offset points")
    for j, name in enumerate(model["col_names"]):
        ax.annotate(name, (G[j, d1], G[j, d2]), color="tab:red", weight="bold",
                    xytext=(4, 4), textcoords="offset points")
    ax.axhline(0, color="grey", lw=0.8)
    ax.axvline(0, color="grey", lw=0.8)
    ax.set_xlabel(f"Axis {d1 + 1} ({pct[d1]:.1f}%)")
    ax.set_ylabel(f"Axis {d2 + 1} ({pct[d2]:.1f}%)")
    ax.set_title("Correspondence analysis: neighbourhoods and incident types")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# --------------------------------------------------------------------- main
def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_PATH.parent.mkdir(exist_ok=True)

    N = load_table()
    pd.set_option("display.width", 140)

    print("=== 1. Contingency table with margins ===")
    print(table_with_margins(N))
    print("\n=== 2. Row profiles ===")
    print(row_profiles(N).round(3))
    print("\n=== 2b. Column profiles ===")
    print(column_profiles(N).round(3))

    test = chi_square_test(N)
    print("\n=== 3. Chi-square test ===")
    print(f"chi2 = {test['chi2']:.2f}, dof = {test['dof']}, p-value = {test['p_value']:.3g}")
    print(f"Cramer's V = {test['cramer_v']:.3f}")
    print("\nStandardised residuals:")
    print(test["std_residuals"].round(2))

    model = correspondence_analysis(N)
    print("\n=== 4. Eigenvalues and inertia ===")
    print(model["inertia"].round(4))
    print(f"Total inertia = {model['total_inertia']:.4f}"
          f"  (chi2 / n = {test['total_inertia']:.4f})")
    print(f"Axes retained (eigenvalue > mean): {model['n_axes']}")

    print("\n=== 5. Row coordinates, contributions (%) and cos2 (axes 1-2) ===")
    print(pd.concat(
        {"coord": model["row_coords"].iloc[:, :2],
         "ctr %": model["row_ctr"].iloc[:, :2],
         "cos2": model["row_cos2"].iloc[:, :2]}, axis=1).round(3))
    print("\n=== Column coordinates, contributions (%) and cos2 (axes 1-2) ===")
    print(pd.concat(
        {"coord": model["col_coords"].iloc[:, :2],
         "ctr %": model["col_ctr"].iloc[:, :2],
         "cos2": model["col_cos2"].iloc[:, :2]}, axis=1).round(3))

    # check: the transition formula must give back the row coordinates
    check = np.vstack([project_row(N.iloc[i].values, model) for i in range(len(N))])
    print("\nTransition formula reproduces row coordinates:",
          np.allclose(check, model["F"]))

    # save tables, figures and model parameters
    table_with_margins(N).to_csv(TABLE_DIR / "contingency_table.csv")
    model["inertia"].to_csv(TABLE_DIR / "inertia.csv")
    model["row_coords"].to_csv(TABLE_DIR / "row_coords.csv")
    model["col_coords"].to_csv(TABLE_DIR / "col_coords.csv")
    test["std_residuals"].to_csv(TABLE_DIR / "std_residuals.csv")
    plot_scree(model, FIG_DIR / "scree.png")
    plot_map(model, FIG_DIR / "ca_map.png")

    keep = ["row_names", "col_names", "r", "c", "sv", "eig", "n_axes", "F", "G"]
    joblib.dump({k: model[k] for k in keep}, MODEL_PATH)
    print(f"\nSaved: tables in {TABLE_DIR}, figures in {FIG_DIR}, model in {MODEL_PATH}")


if __name__ == "__main__":
    main()
