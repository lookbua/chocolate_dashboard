class DataCalculator:
    def __init__(self, df, filter_product):
        self.selected_products = filter_product[0]
        self.overall_liking_score = filter_product[1]
        self.purchase_intent_score = filter_product[2]
        self.filtered_df = df[
            (df["Product"].isin(self.selected_products))
            & (df["Overall_Liking"] >= self.overall_liking_score[0])
            & (df["Overall_Liking"] <= self.overall_liking_score[1])
            & (df["Purchase_Intent"] >= self.purchase_intent_score[0])
            & (df["Purchase_Intent"] <= self.purchase_intent_score[1])
        ]

    def mean_score(self, mean_score_type):
        column_name = mean_score_type.replace(" Score", "").replace(" ", "_")
        mean_value = self.filtered_df[column_name].mean()

        return f"{mean_value:.2f}"

    def top_percentage(self):
        result = {}
        for product in self.selected_products:
            product_df = self.filtered_df[self.filtered_df["Product"] == product]
            print(
                "product_df",
                len(product_df),
                product_df["Overall_Liking"].between(7, 9).sum(),
                product_df["Purchase_Intent"].between(4, 5).sum(),
            )
            total = len(product_df)
            result[product] = {
                "Overall_Liking": (
                    f"{product_df['Overall_Liking'].between(7, 9).sum() / total:.2%}"
                    if total
                    else "0.00%"
                ),
                "Purchase_Intent": (
                    f"{product_df['Purchase_Intent'].between(4, 5).sum() / total:.2%}"
                    if total
                    else "0.00%"
                ),
            }
            print(result)
        return result

    def get_descriptors(self):
        descriptors = {}
        descriptors_columns = self.filtered_df.columns[4:].tolist()
        for product in self.selected_products:
            product_df = self.filtered_df[self.filtered_df["Product"] == product]
            total = len(product_df)
            descriptors[product] = (
                (product_df.iloc[:, 4:].sum() / total * 100).map(lambda x: f"{x:.2f}%")
                if total
                else "0.00%"
            )
        print("descriptors", descriptors)
        return descriptors
