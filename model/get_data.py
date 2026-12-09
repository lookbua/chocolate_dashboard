import pandas as pd

from pandas.api.types import (
    is_integer_dtype,
    is_string_dtype,
    is_numeric_dtype,
)

REQUIRED_SCHEMA = {
    "Product_Codes": {"Product": is_integer_dtype, "Product_Name": is_string_dtype},
    "Data": {
        "Respondent_ID": is_integer_dtype,
        "Product": is_integer_dtype,
        "Overall_Liking": is_numeric_dtype,
        "Purchase_Intent": is_numeric_dtype,
    },
}


class GetData:
    """Load, validate, and preprocess data.

    Attributes:
        data_source (str): Path to the source Excel file.
    """

    def __init__(self, data_source):
        self.data_source = data_source

    def fetch_data(self, sheet_name: str) -> pd.DataFrame:
        """Load and validate data from the specified Excel sheet.

        Args:
            sheet_name: Name of the Excel sheet to load.

        Returns:
            Validated DataFrame.

        Raises:
            FileNotFoundError: If the source file cannot be found.
            ValueError: If the sheet does not exist, required columns are missing, or column data types are invalid.
        """
        df = pd.read_excel(self.data_source, sheet_name=sheet_name)
        required = REQUIRED_SCHEMA.get(sheet_name, set())
        missing = required.keys() - set(df.columns)
        if missing:
            raise ValueError(
                f"Sheet '{sheet_name}' is missing columns: {sorted(missing)}"
            )

        for column, validator in required.items():
            if not validator(df[column]):
                raise ValueError(
                    f"Sheet '{sheet_name}': "
                    f"Column '{column}' has an invalid data type"
                )

        return df

    def load_data(self) -> tuple[dict, pd.DataFrame]:
        """Load and preprocess product and sensory research data.

        Returns:
            Product code-to-name mapping and processed DataFrame
            with product codes replaced by product names.

        Raises:
            FileNotFoundError: If the source file cannot be found.
            ValueError: If source data validation fails or a required
                sheet does not exist.
        """
        codes_df = self.fetch_data("Product_Codes")
        product_dict = codes_df.set_index("Product")["Product_Name"].to_dict()

        data_df = self.fetch_data("Data")
        data_df["Product"] = data_df["Product"].replace(product_dict)
        return product_dict, data_df
