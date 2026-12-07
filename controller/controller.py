import streamlit as st
import logging

from model.get_data import GetData
from view.show_data import (
    configure_page,
    show_filter,
    show_dashboard,
    show_mean_scores,
    show_top_percentage,
    show_descriptors,
    show_superior,
    show_error_message,
    show_available_product
)
from service.calculate_data import DataCalculator


logger = logging.getLogger(__name__)


class DashboardController:
    def __init__(self, path):
        self.data_model = GetData(path)
        self.product_dict = None
        self.processed_data = None

    def load_data(self):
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

    def run(self):
        
        configure_page()
        
        if not self.load_data():
            return

        # Display filters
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

    def handle_empty_results(self, dashboard):
        message = "No results match your current filters."
        logger.info(message)

        for key, placeholder in dashboard.items():
            if "placeholder" in key:
                placeholder.info(message)

    def run_analysis(self, calculator, dashboard):
        logger.info("Run analysis")
        
        self.find_missing_product(calculator, dashboard)
        
        # Mean Score
        try:
            mean_score = calculator.mean_score(
                mean_score_type=dashboard["mean_score_type"]
            )
        except Exception as e:
            logger.error("Error occurred while calculating mean score: %s", str(e))
            show_error_message(
                f"Error occurred while calculating mean score",
                dashboard["mean_placeholder"],
            )
        else:
            logger.info("Mean score results: %s", mean_score)
            show_mean_scores(dashboard["mean_placeholder"], mean_score)

        # Top %
        try:
            top_per = calculator.top_percentage()
        except Exception as e:
            logger.error("Error occurred while calculating top percentage: %s", str(e))
            show_error_message(
                f"Error occurred while calculating top percentage",
                dashboard["top_box_placeholder"],
            )
        else:
            logger.info("Top percentage results: %s", top_per)
            show_top_percentage(dashboard["top_box_placeholder"], top_per)

        # Descriptors
        try:
            descriptors = calculator.get_descriptors()
        except Exception as e:
            logger.error("Error occurred while calculating descriptors: %s", str(e))
            show_error_message(
                f"Error occurred while calculating descriptors",
                dashboard["descriptors_placeholder"],
            )
        else:
            logger.info("Descriptors results: %s", descriptors)
            show_descriptors(dashboard["descriptors_placeholder"], descriptors)

        # Superior
        if not calculator.can_calculate_superior():
            message = (
                "Cannot generate result: Fewer than 3 products remain after filtering"
            )
            show_superior(dashboard["superior_placeholder"], message)
            logger.info("Superior results: %s", message)
        else:
            try:
                superior_result = calculator.superior_calculation()
            except Exception as e:
                logger.error("Error occurred while calculating superior: %s", str(e))
                show_error_message(
                    f"Error occurred while calculating superior",
                    dashboard["superior_placeholder"],
                )
            else:
                logger.info("Superior results: %s", superior_result)
                show_superior(dashboard["superior_placeholder"], superior_result)
                
    def find_missing_product(self, calculator,dashboard):
        available_products = set(calculator.filtered_df["Product"].unique())
        missing = [product for product in calculator.selected_products if product not in available_products]
        if missing:
            show_available_product(dashboard["available_product"], f"No responses remaining for: **{', '.join(missing)}**")
        