import logging
from typing import Callable
from streamlit.delta_generator import DeltaGenerator
from model.get_data import GetData
from view.show_data import (
    show_filter,
    show_dashboard,
    show_mean_scores,
    show_top_percentage,
    show_descriptors,
    show_superior,
    show_error_message,
    show_available_product,
)
from service.calculate_data import DataCalculator

logger = logging.getLogger(__name__)


class DashboardController:
    """Coordinate the chocolate dashboard workflow.

    Manage data loading, user interactions, statistical analysis,
    and communication between the Model, Service, and View.

    Attributes:
        data_model (GetData): Model responsible for loading and preprocessing data.
        product_dict (dict or None): Mapping of product codes to product names.
        processed_data (pd.DataFrame or None): Preprocessed data
    """

    def __init__(self, path):
        self.data_model = GetData(path)
        self.product_dict = None
        self.processed_data = None

    def load_data(self) -> bool:
        """Load data and handle any loading errors.

        Returns:
            True if successful, False otherwise.
        """
        try:
            self.product_dict, self.processed_data = self.data_model.load_data()
        except FileNotFoundError:
            show_error_message("The data file could not be found.")
            logger.error("Data Source file not found")
            return False
        except ValueError as e:
            show_error_message(f"Source Data Error: {str(e)}")
            logger.error("Error occurred while processing data: %s", str(e))
            return False
        except Exception as e:
            show_error_message("Could not load the data file.")
            logger.error("Unexpected error occurred while loading data: %s", str(e))
            return False
        return True

    def run(self) -> None:
        """Coordinate data loading, filtering, analysis, and dashboard display."""
        if not self.load_data():
            return

        # Display filters
        print(type(self.product_dict.values()))
        filter_list = show_filter(all_products=self.product_dict.values())

        # log the selected filters
        logger.info("Selected Filters: Products: %s", filter_list[0])
        logger.info("Selected Filters: Overall Liking: %s", filter_list[1])
        logger.info("Selected Filters: Purchase Intent: %s", filter_list[2])

        try:
            calculator = DataCalculator(
                df=self.processed_data, filter_product=filter_list
            )
        except Exception as e:
            show_error_message("Unexpected error occurred after filtering")
            logger.error("Error occurred after filtering data: %s", str(e))
            return

        # Display dashboard
        dashboard = show_dashboard()

        # Check empty data
        if calculator.filtered_df.empty:
            self.handle_empty_results(dashboard)
        else:
            self.run_analysis(calculator, dashboard)

    def handle_empty_results(self, dashboard: dict) -> None:
        """Display an informational message when the filtered data is empty.

        Args:
            dashboard: Dictionary containing dashboard placeholders and related variables.
        """
        message = "No results match your current filters."
        logger.info(message)

        for key, placeholder in dashboard.items():
            if "placeholder" in key:
                placeholder.info(message)

    def run_analysis(self, calculator: DataCalculator, dashboard: dict) -> None:
        """Coordinate statistical analysis and display the results.

        Args:
            calculator: Service responsible for statistical calculations.
            dashboard: Dictionary containing dashboard placeholders
                and related variables.
        """
        logger.info("Run analysis")

        self.find_missing_product(calculator, dashboard)

        self._run_section(
            name="mean score",
            placeholder=dashboard["mean_placeholder"],
            calculate=lambda: calculator.mean_score(
                mean_score_type=dashboard["mean_score_type"]
            ),
            display=show_mean_scores,
        )
        self._run_section(
            name="top percentage",
            placeholder=dashboard["top_box_placeholder"],
            calculate=calculator.top_percentage,
            display=show_top_percentage,
        )
        self._run_section(
            name="descriptors",
            placeholder=dashboard["descriptors_placeholder"],
            calculate=calculator.get_descriptors,
            display=show_descriptors,
        )
        self._run_superior(calculator, dashboard["superior_placeholder"])

    def _run_section(
        self,
        name: str,
        placeholder: DeltaGenerator,
        calculate: Callable,
        display: Callable,
    ) -> None:
        """Execute and display an analysis section with calculation error handling.

        Args:
            name: Name of the analysis section.
            placeholder: Streamlit container for displaying results.
            calculate: Function that calculates the results.
            display: Function that displays the results.
        """
        try:
            result = calculate()
        except Exception:
            logger.exception("Error occurred while calculating %s", name)
            show_error_message(f"Error occurred while calculating {name}", placeholder)
            return

        logger.info("%s results: %s", name.capitalize(), result)
        display(placeholder, result)

    def _run_superior(self, calculator: DataCalculator, placeholder: Callable) -> None:
        """Run and display superiority analysis if sufficient products remain.

        Args:
            calculator: Service responsible for statistical calculations.
            placeholder: Streamlit container for displaying superiority results.
        """
        if not calculator.can_calculate_superior():
            logger.info(
                "Superior results: %s",
                "Cannot generate result: Fewer than 3 products remain after filtering",
            )
            show_superior(
                placeholder,
                "Cannot generate result: Fewer than 3 products remain after filtering",
            )
            return

        self._run_section(
            name="superior",
            placeholder=placeholder,
            calculate=calculator.superior_calculation,
            display=show_superior,
        )

    def find_missing_product(self, calculator: DataCalculator, dashboard: dict) -> None:
        """Identify and display selected products with no remaining responses after filter.

        Args:
            calculator: Service containing selected products and filtered data.
            dashboard: Dictionary containing dashboard placeholders and related variables.
        """
        available_products = set(calculator.filtered_df["Product"].unique())
        missing = [
            product
            for product in calculator.selected_products
            if product not in available_products
        ]
        if missing:
            show_available_product(
                dashboard["available_product"],
                f"No responses remaining for: **{', '.join(missing)}**",
            )
