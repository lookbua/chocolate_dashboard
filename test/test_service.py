import pandas as pd
import pytest
from scipy import stats

from service.calculate_data import DataCalculator

ALL_RANGE_LIKING = (1, 9)
ALL_RANGE_INTENT = (1, 5)


@pytest.fixture
def df():
    rows = []
    liking = {"A": [9, 8, 9, 8], "B": [7, 5, 6, 5], "C": [4, 3, 4, 2]}
    intent = {"A": [5, 4, 5, 4], "B": [4, 2, 3, 2], "C": [1, 2, 1, 2]}
    sweet = {"A": [1, 1, 1, 0], "B": [1, 0, 0, 0], "C": [0, 0, 0, 0]}
    bitter = {"A": [0, 0, 0, 0], "B": [1, 1, 0, 0], "C": [1, 1, 1, 1]}
    for p in "ABC":
        for i in range(4):
            rows.append(
                {
                    "Respondent_ID": i + 1,
                    "Product": p,
                    "Overall_Liking": liking[p][i],
                    "Purchase_Intent": intent[p][i],
                    "Sweet": sweet[p][i],
                    "Bitter": bitter[p][i],
                }
            )
    return pd.DataFrame(rows)


def data_calculator(
    df, products=("A", "B", "C"), liking=ALL_RANGE_LIKING, intent=ALL_RANGE_INTENT
):
    selected_filter = (list(products), liking, intent)
    return DataCalculator(df, selected_filter)


# filtering / ordering
def test_filters_by_product(df):
    calc = data_calculator(df, products=["A", "B"])
    assert set(calc.filtered_df["Product"]) == {"A", "B"}


def test_filters_by_liking_range_inclusive(df):
    calc = data_calculator(df, liking=(8, 9))
    assert calc.filtered_df["Overall_Liking"].between(8, 9).all()
    assert set(calc.filtered_df["Product"]) == {"A"}


def test_filters_by_intent_range(df):
    calc = data_calculator(df, intent=(4, 5))
    assert (calc.filtered_df["Purchase_Intent"] >= 4).all()


def test_result_order_follows_selected_products(df):
    calc = data_calculator(df, products=["C", "A"])
    assert list(calc.mean_score("Overall_Liking").keys()) == ["C", "A"]


def test_product_with_no_rows_after_filter_is_dropped(df):
    calc = data_calculator(df, liking=(8, 9))
    assert list(calc.mean_score("Overall_Liking").keys()) == ["A"]


# mean_score
def test_mean_overall_liking(df):
    calculator = data_calculator(df)
    result = calculator.mean_score("Overall_Liking")

    assert result == {"A": 8.5, "B": 5.75, "C": 3.25}


def test_mean_purchase_intent(df):
    calculator = data_calculator(df)
    result = calculator.mean_score("Purchase_Intent")

    assert result == {"A": 4.5, "B": 2.75, "C": 1.5}


# top_percentage
def test_top_percentage(df):
    result = data_calculator(df).top_percentage()
    assert result.loc["A"].to_dict() == pytest.approx(
        {"Overall_Liking": 100.0, "Purchase_Intent": 100.0}
    )
    assert result.loc["B"].to_dict() == pytest.approx(
        {"Overall_Liking": 25.0, "Purchase_Intent": 25.0}
    )
    assert result.loc["C"].to_dict() == pytest.approx(
        {"Overall_Liking": 0.0, "Purchase_Intent": 0.0}
    )


# get_descriptors
def test_get_descriptors(df):
    result = data_calculator(df).get_descriptors()
    assert result.loc["A", "Sweet"] == pytest.approx(75.0)
    assert result.loc["B", "Bitter"] == pytest.approx(50.0)
    assert result.loc["C", "Bitter"] == pytest.approx(100.0)
    assert set(result.columns) == {"Sweet", "Bitter"}


# can_calculate_superior
def test_can_calculate_superior_true_with_three(df):
    assert data_calculator(df).can_calculate_superior() is True


def test_can_calculate_superior_false_with_two(df):
    assert data_calculator(df, products=["A", "B"]).can_calculate_superior() is False


# superior_calculation
def test_superior_happy_path(df):
    out = data_calculator(df).superior_calculation()
    assert out["max_products"] == "A"
    assert out["superior"] == "Superior"
    res = out["results"]
    assert list(res["Comparison"]) == ["A vs B", "A vs C"]
    assert list(res.columns) == [
        "Comparison",
        "Mean Difference",
        "T-statistic",
        "P-value",
        "N",
        "Superior_result",
    ]
    assert (res["N"] == 4).all()


def test_superior_matches_scipy(df):
    out = data_calculator(df).superior_calculation()
    a = df[df.Product == "A"].sort_values("Respondent_ID")["Overall_Liking"].values
    b = df[df.Product == "B"].sort_values("Respondent_ID")["Overall_Liking"].values
    expected = stats.ttest_rel(a, b, alternative="greater")
    row = out["results"].iloc[0]
    assert row["P-value"] == pytest.approx(expected.pvalue)
    assert row["T-statistic"] == pytest.approx(expected.statistic)


def test_superior_tie_returns_message(df):
    df = df.copy()
    df.loc[df.Product == "B", "Overall_Liking"] = df.loc[
        df.Product == "A", "Overall_Liking"
    ].values
    out = data_calculator(df).superior_calculation()
    assert isinstance(out, str) and "tied" in out


def test_superior_not_superior_when_one_comparison_fails(df):
    df = df.copy()
    df.loc[df.Product == "A", "Overall_Liking"] = [6, 5, 7, 5]
    df.loc[df.Product == "B", "Overall_Liking"] = [7, 4, 5, 6]
    out = data_calculator(df).superior_calculation()
    assert out["superior"] == "Not Superior"


def test_superior_zero_variance_returns_message(df):
    df = df.copy()
    df.loc[df.Product == "C", "Overall_Liking"] = (
        df.loc[df.Product == "A", "Overall_Liking"].values - 5
    )
    out = data_calculator(df).superior_calculation()
    assert isinstance(out, str) and "Cannot generate result" in out


def test_superior_not_enough_overlap(df):
    df = df[~((df.Product == "C") & (df.Respondent_ID != 1))]
    out = data_calculator(df).superior_calculation()
    assert isinstance(out, str) and "Cannot generate result" in out
