import pandas as pd

REQUIRED_COLUMNS = {
    "Product_Codes": {"Product", "Product_Name"},
    "Data": {"Respondent_ID", "Product", "Overall_Liking", "Purchase_Intent"},
}


class GetData:
    def __init__(self, data_source):
        self.data_source = data_source

    def fetch_data(self, sheet_name):
        df = pd.read_excel(self.data_source, sheet_name=sheet_name)
        required = REQUIRED_COLUMNS.get(sheet_name, set())
        missing = required - set(df.columns)
        if missing:
            raise ValueError(
                f"Sheet '{sheet_name}' is missing columns: {sorted(missing)}"
            )
        return df

    def load_data(self):
        codes_df = self.fetch_data("Product_Codes")
        product_dict = codes_df.set_index("Product")["Product_Name"].to_dict()

        data_df = self.fetch_data("Data")
        data_df["Product"] = data_df["Product"].replace(product_dict)
        return product_dict, data_df
