import pandas as pd


class GetData:
    def __init__(self, data_source):
        self.data_source = data_source

    def fetch_data(self, sheet_name):
        return pd.read_excel(self.data_source, sheet_name=sheet_name)

    def product_names_dict(self, df):
        return df.set_index("Product")["Product_Name"].to_dict()

    def process_data(self, df, product_dict):
        df = df.copy()
        df["Product"] = df["Product"].replace(product_dict)
        return df
