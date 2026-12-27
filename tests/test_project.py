"""Automated tests: data preparation, analysis, prediction, application.

Run from the repository root:  python -m pytest
(The model file is created by: python src/analysis.py)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import analysis  # noqa: E402
import predict  # noqa: E402
import preparation  # noqa: E402


@pytest.fixture(scope="module")
def table():
    return analysis.load_table()


@pytest.fixture(scope="module")
def model(table):
    if not predict.MODEL_PATH.exists():
        analysis.main()
    return predict.load_model()


# ------------------------------------------------------------ preparation
def test_data_meets_afc_minimum(table):
    assert table.shape[0] >= 4 and table.shape[1] >= 4
    assert table.values.sum() >= 200
    assert (table.values >= 0).all()


def test_clean_table_handles_dirty_data():
    raw = pd.DataFrame(
        {"A": [10, "x", 5, 7], "B": [3, 4, None, 8], "C": [1, 1, 1, 1], "Empty": [0, 0, 0, 0]},
        index=[" n1", "n2", "n3", "n1"],
    )
    clean = preparation.clean_table(raw)
    assert list(clean.index) == ["n1", "n2", "n3"]      # trimmed, duplicate removed
    assert "Empty" not in clean.columns                 # empty column dropped
    assert clean.isna().sum().sum() == 0                # no missing values left


def test_negative_counts_rejected():
    with pytest.raises(ValueError):
        preparation.clean_table(pd.DataFrame({"A": [-1, 2], "B": [3, 4]}))


def test_too_small_table_rejected():
    with pytest.raises(ValueError):
        preparation.check_afc_requirements(pd.DataFrame({"A": [10, 20], "B": [30, 40]}))


# --------------------------------------------------------------- analysis
def test_total_inertia_equals_chi2_over_n(table):
    test = analysis.chi_square_test(table)
    ca = analysis.correspondence_analysis(table)
    assert ca["total_inertia"] == pytest.approx(test["chi2"] / test["n"])
    assert 0 < test["cramer_v"] < 1


def test_masses_and_inertia_percentages(table):
    ca = analysis.correspondence_analysis(table)
    assert ca["r"].sum() == pytest.approx(1) and ca["c"].sum() == pytest.approx(1)
    assert ca["inertia"]["Inertia (%)"].sum() == pytest.approx(100)


def test_contributions_sum_to_100(table):
    ca = analysis.correspondence_analysis(table)
    assert ca["row_ctr"].sum().values == pytest.approx(100)
    assert ca["col_ctr"].sum().values == pytest.approx(100)


def test_transition_formula_reproduces_coordinates(table, model):
    ca = analysis.correspondence_analysis(table)
    projected = np.vstack([analysis.project_row(row, ca) for row in table.values])
    assert np.allclose(projected, ca["F"])


# ------------------------------------------------------------- prediction
def test_known_neighbourhood_lands_on_itself(table, model):
    for i, name in enumerate(table.index):
        res = predict.predict(table.loc[name].to_dict(), model)
        assert np.allclose(res["coordinates"], model["F"][i], atol=1e-3)
        assert res["nearest_neighbourhoods"][0]["neighbourhood"] == name


def test_road_accident_profile_predicted(model):
    res = predict.predict(
        {"Theft": 30, "Burglary": 10, "Assault": 15, "Road accident": 55, "Fire": 6, "Vandalism": 9},
        model,
    )
    assert res["prediction"] == "Road accident"


def test_average_profile_has_no_over_representation(model):
    res = predict.predict(
        {"Theft": 27, "Burglary": 14, "Assault": 17, "Road accident": 20, "Fire": 12, "Vandalism": 10},
        model,
    )
    assert res["prediction"].startswith("No significant")


def test_counts_and_percentages_give_same_position(model):
    counts = {"Theft": 30, "Burglary": 10, "Assault": 15, "Road accident": 55, "Fire": 6, "Vandalism": 9}
    doubled = {k: 2 * v for k, v in counts.items()}
    a, b = predict.predict(counts, model), predict.predict(doubled, model)
    assert np.allclose(a["coordinates"], b["coordinates"])


@pytest.mark.parametrize(
    "bad",
    [
        {"Theft": 1},                                                         # missing fields
        {"Theft": -1, "Burglary": 1, "Assault": 1, "Road accident": 1, "Fire": 1, "Vandalism": 1},
        {"Theft": "abc", "Burglary": 1, "Assault": 1, "Road accident": 1, "Fire": 1, "Vandalism": 1},
        {"Theft": 0, "Burglary": 0, "Assault": 0, "Road accident": 0, "Fire": 0, "Vandalism": 0},
        {"Robbery": 5, "Theft": 1, "Burglary": 1, "Assault": 1, "Road accident": 1, "Fire": 1, "Vandalism": 1},
        {"Theft": float("nan"), "Burglary": 1, "Assault": 1, "Road accident": 1, "Fire": 1, "Vandalism": 1},
        "not a dictionary",
    ],
)
def test_bad_input_gives_clear_error(model, bad):
    with pytest.raises(ValueError):
        predict.predict(bad, model)


# ------------------------------------------------------------ application
def test_app_runs_without_error(model):
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=60).run()
    assert not at.exception
    at.button[0].click().run()
    assert not at.exception
    assert len(at.success) == 1
