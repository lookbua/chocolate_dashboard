import pandas as pd

REQUIRED_COLUMNS = {
    "Product_Codes": {"Product", "Product_Name"},
    "Data": {"Respondent_ID","Product", "Overall_Liking", "Purchase_Intent"},  
}

class GetData:
    def __init__(self, data_source):
        self.data_source = data_source

    def fetch_data(self, sheet_name):
        df = pd.read_excel(self.data_source, sheet_name=sheet_name)
        required = REQUIRED_COLUMNS.get(sheet_name, set())
        missing = required - set(df.columns)
        print("missing columns:", missing)
        if missing:
            raise ValueError(
                f"Sheet '{sheet_name}' is missing columns: {sorted(missing)}"
            )
        return df

    def product_names_dict(self, df):
        return df.set_index("Product")["Product_Name"].to_dict()

    def process_data(self, df, product_dict):
        df = df.copy()
        df["Product"] = df["Product"].replace(product_dict)
        return df
