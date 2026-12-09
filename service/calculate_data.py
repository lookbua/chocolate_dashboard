import pandas as pd
from scipy import stats
from itertools import product

LIKING_TOP_BOX = (7, 9)
INTENT_TOP_BOX = (4, 5)
DEFAULT_ALPHA = 0.05
FIRST_DESCRIPTOR_COL = 4


class DataCalculator:
    """Perform statistical analysis on filtered sensory research data.

    Attributes:
        selected_products (list[str]): Products selected for analysis.
        filtered_df (pd.DataFrame): Data satisfying the selected filters.
    """

    def __init__(self, df: pd.DataFrame, filter_product: tuple):
        """Initialize the calculator and filter the source data.

        Args:
            df: Source sensory research data.
            filter_product: Selected products, overall liking range,
                and purchase intent range.
        """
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

    def _ordered(self, frame: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
        """Reorder results by selected products and remove missing results."""
        return frame.reindex(self.selected_products).dropna(how="all")

    def mean_score(self, mean_score_type: str) -> dict:
        """Calculate the mean score for each product.

        Args:
            mean_score_type: Overall_Liking or Purchase_Intent.

        Returns:
            Product names mapped to mean scores rounded to two decimal places.
        """
        means = self.filtered_df.groupby("Product")[mean_score_type].mean().round(2)
        result = self._ordered(means).to_dict()
        return result

    def top_percentage(self) -> dict[str, dict[str, float]]:
        """Calculate top-box percentages for each product.

        Returns:
            Product names mapped to Overall liking and Purchase intent top-box percentages.
        """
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

    def get_descriptors(self) -> dict[str, pd.Series]:
        """Calculate descriptor selection percentages for each product.

        Returns:
            Product names mapped to their descriptor percentages.
        """
        descriptors_list = self.filtered_df.iloc[
            :, FIRST_DESCRIPTOR_COL:
        ].columns.to_list()
        descriptors = self.filtered_df.groupby("Product")[descriptors_list].mean() * 100
        result = self._ordered(descriptors.round(2))

        return {product: row for product, row in result.iterrows()}

    def can_calculate_superior(self) -> bool:
        """Check whether at least three products remain after filtering."""
        return self.filtered_df["Product"].nunique() >= 3

    def superior_calculation(self) -> dict | str:
        """Determine whether the highest-rated product is superior.

        Compare the product with the highest mean overall liking score
        against all other remaining products using paired one-tailed
        t-tests at a 5% significance level.

        A product is superior only if all comparisons are statistically
        significant.

        Returns:
            Superiority status and statistical test results, or a message
            explaining why the analysis cannot be performed.
        """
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
                    f"{product1} and {product2} "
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
