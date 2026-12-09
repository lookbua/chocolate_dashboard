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
    def __init__(self, data_source):
        self.data_source = data_source

    def fetch_data(self, sheet_name):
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

    def load_data(self):
        codes_df = self.fetch_data("Product_Codes")
        product_dict = codes_df.set_index("Product")["Product_Name"].to_dict()

        data_df = self.fetch_data("Data")
        data_df["Product"] = data_df["Product"].replace(product_dict)
        return product_dict, data_df
