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
