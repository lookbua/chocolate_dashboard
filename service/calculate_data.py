import pandas as pd
from scipy import stats
from itertools import product


class DataCalculator:
    def __init__(self, df, filter_product):
        (
            self.selected_products,
            self.overall_liking_score,
            self.purchase_intent_score,
        ) = filter_product
        self.filtered_df = df[
            (df["Product"].isin(self.selected_products))
            & df["Overall_Liking"].between(*self.overall_liking_score)
            & df["Purchase_Intent"].between(*self.purchase_intent_score)
        ]

    def mean_score(self, mean_score_type):
        column_name = mean_score_type.replace(" Score", "").replace(" ", "_")
        result = {}
        for product in self.selected_products:
            product_df = self.filtered_df[self.filtered_df["Product"] == product]
            mean_value = product_df[column_name].mean()
            result[product] = f"{mean_value:.2f}"
            print("mean_score", product, mean_value, result[product])
        return result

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

    def superior_calculation(self):
        results = []
        alpha = 0.05

        # find highest mean score product
        mean_scores = self.filtered_df.groupby("Product")["Overall_Liking"].mean()
        max_products = mean_scores[mean_scores == mean_scores.max()].index.tolist()
        other_products = mean_scores.index.difference(max_products).tolist()

        # prepare data for paired t-tests
        comparisons = list(product(max_products, other_products))
        customer_ratings = self.filtered_df.pivot_table(
            index="Respondent_ID", columns="Product", values="Overall_Liking"
        )

        # paired t-tests
        for product1, product2 in comparisons:

            paired = customer_ratings[[product1, product2]].dropna()

            result = stats.ttest_rel(
                paired[product1], paired[product2], alternative="greater"
            )
            results.append(
                {
                    "Comparison": f"{product1} vs {product2}",
                    "Mean Difference": (paired[product1] - paired[product2]).mean(),
                    "T-statistic": result.statistic,
                    "P-value": result.pvalue,
                    "N": len(paired),
                }
            )
        results_df = pd.DataFrame(results).reindex(
            columns=["Comparison", "Mean Difference", "T-statistic", "P-value", "N"]
        )
        superior_result = (
            "Superior" if (results_df["P-value"] < alpha).all() else "Not Superior"
        )
        return {
            "results": pd.DataFrame(results),
            "max_products": max_products[0],
            "superior": superior_result,
        }
