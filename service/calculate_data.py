import pandas as pd
from scipy import stats
from itertools import product

LIKING_TOP_BOX = (7, 9)
INTENT_TOP_BOX = (4, 5)
DEFAULT_ALPHA = 0.05
FIRST_DESCRIPTOR_COL = 4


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

    def _ordered(self, frame: pd.DataFrame) -> pd.DataFrame:
        return frame.reindex(self.selected_products).dropna(how="all")

    def mean_score(self, mean_score_type):
        means = self.filtered_df.groupby("Product")[mean_score_type].mean().round(2)
        result = self._ordered(means).to_dict()
        return result

    def top_percentage(self):
        df = self.filtered_df
        flags = pd.DataFrame(
            {
                "Product": df["Product"],
                "Overall_Liking": df["Overall_Liking"].between(*LIKING_TOP_BOX),
                "Purchase_Intent": df["Purchase_Intent"].between(*INTENT_TOP_BOX),
            }
        )
        top_per = flags.groupby("Product").mean() * 100
        result = self._ordered(top_per.round(2)).to_dict("index")
        return result

    def get_descriptors(self):
        descriptors_list = self.filtered_df.iloc[
            :, FIRST_DESCRIPTOR_COL:
        ].columns.to_list()
        descriptors = self.filtered_df.groupby("Product")[descriptors_list].mean() * 100
        result = self._ordered(descriptors.round(2))

        return {product: row for product, row in result.iterrows()}

    def can_calculate_superior(self):
        return self.filtered_df["Product"].nunique() >= 3

    def superior_calculation(self):
        results = []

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
                        "Superior" if result.pvalue < DEFAULT_ALPHA else "Not Superior"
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
            "Superior"
            if (results_df["P-value"] < DEFAULT_ALPHA).all()
            else "Not Superior"
        )
        return {
            "results": results_df,
            "max_products": max_products[0],
            "superior": superior_result,
        }
