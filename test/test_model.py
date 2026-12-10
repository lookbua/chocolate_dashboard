import pandas as pd
import pytest

from model.get_data import GetData


@pytest.fixture
def excel_file(tmp_path):
    path = tmp_path / "survey.xlsx"
    codes = pd.DataFrame({"Product": [101, 102], "Product_Name": ["A", "B"]})
    data = pd.DataFrame(
        {
            "Respondent_ID": [1, 2, 3],
            "Product": [101, 102, 101],
            "Overall_Liking": [7, 5, 6],
            "Purchase_Intent": [4, 3, 4],
        }
    )
    with pd.ExcelWriter(path) as writer:
        codes.to_excel(writer, sheet_name="Product_Codes", index=False)
        data.to_excel(writer, sheet_name="Data", index=False)
    return path


def test_fetch_data_returns_dataframe(excel_file):
    df = GetData(excel_file).fetch_data("Product_Codes")
    assert list(df.columns) == ["Product", "Product_Name"]


def test_fetch_data_missing_columns_raises(tmp_path):
    path = tmp_path / "missing_column.xlsx"
    pd.DataFrame({"Product": [1]}).to_excel(
        path, sheet_name="Product_Codes", index=False
    )

    with pytest.raises(ValueError, match="Product_Name"):
        GetData(path).fetch_data("Product_Codes")


def test_fetch_data_wrong_data_type(tmp_path):
    path = tmp_path / "wrong_datatype.xlsx"
    pd.DataFrame(
        {
            "Respondent_ID": ["a"],
            "Product": [101],
            "Overall_Liking": [1],
            "Purchase_Intent": [5],
        }
    ).to_excel(path, sheet_name="Data", index=False)

    with pytest.raises(ValueError, match="Respondent_ID") as exc_info:
        GetData(path).fetch_data("Data")


def test_load_data_returns_product_dict(excel_file):
    product_dict, _ = GetData(excel_file).load_data()
    assert product_dict == {101: "A", 102: "B"}


def test_load_data_replaces_codes_with_names(excel_file):
    _, df = GetData(excel_file).load_data()
    assert df["Product"].tolist() == ["A", "B", "A"]
