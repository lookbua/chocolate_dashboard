import pandas as pd
from scipy import stats
from itertools import product


class DataCalculator:
    def __init__(self, df, filter_product):
        (
            self.selected_products,
            overall_liking_score,
            purchase_intent_score,
        ) = filter_product
        self.filtered_df = df[
            (df["Product"].isin(self.selected_products))
            & df["Overall_Liking"].between(*overall_liking_score)
            & df["Purchase_Intent"].between(*purchase_intent_score)
        ]

    def mean_score(self, mean_score_type):
        result = {}
        for product in self.selected_products:
            product_df = self.filtered_df[self.filtered_df["Product"] == product]
            if product_df.empty:
                continue
            mean_value = product_df[mean_score_type].mean()
            result[product] = round(mean_value, 2)
        return result

    def top_percentage(self):
        result = {}
        for product in self.selected_products:
            product_df = self.filtered_df[self.filtered_df["Product"] == product]
            if product_df.empty:
                continue
            total = len(product_df)
            result[product] = {
                "Overall_Liking": (
                    round(
                        (product_df["Overall_Liking"].between(7, 9).sum())
                        * 100
                        / total,
                        2,
                    )
                    if total
                    else 0
                ),
                "Purchase_Intent": (
                    round(
                        (product_df["Purchase_Intent"].between(4, 5).sum())
                        * 100
                        / total,
                        2,
                    )
                    if total
                    else 0
                ),
            }
        return result

    def get_descriptors(self):
        descriptors = {}
        for product in self.selected_products:
            product_df = self.filtered_df[self.filtered_df["Product"] == product]
            if product_df.empty:
                continue
            descriptors[product] = (
                product_df.iloc[:, 4:].sum() / len(product_df) * 100
            ).map(lambda x: round(x, 2))
        return descriptors

    def can_calculate_superior(self):
        return self.filtered_df["Product"].nunique() >= 3

    def superior_calculation(self):
        results = []
        alpha = 0.05

        # find highest mean score product
        mean_scores = self.filtered_df.groupby("Product")["Overall_Liking"].mean()
        max_products = mean_scores[mean_scores == mean_scores.max()].index.tolist()
        if len(max_products) > 1:
            return f"Cannot generate result: {', '.join(max_products)} are tied for the highest mean"
        other_products = mean_scores.index.difference(max_products).tolist()

        # prepare data for paired t-tests
        comparisons = list(product(max_products, other_products))
        customer_ratings = self.filtered_df.pivot_table(
            index="Respondent_ID", columns="Product", values="Overall_Liking"
        )

        # paired t-tests
        for product1, product2 in comparisons:

            paired = customer_ratings[[product1, product2]].dropna()
            diff = paired[product1] - paired[product2]
            if diff.nunique() < 2:
                return (
                    f"Cannot generate result: not enough respondents rated both "
                    f"{product1} and {product2}"
                    f"or zero variance in paired differences."
                )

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
                    "Superior_result": (
                        "Superior" if result.pvalue < alpha else "Not Superior"
                    ),
                }
            )
        results_df = pd.DataFrame(results).reindex(
            columns=[
                "Comparison",
                "Mean Difference",
                "T-statistic",
                "P-value",
                "N",
                "Superior_result",
            ]
        )
        superior_result = (
            "Superior" if (results_df["P-value"] < alpha).all() else "Not Superior"
        )
        return {
            "results": results_df,
            "max_products": max_products[0],
            "superior": superior_result,
        }
