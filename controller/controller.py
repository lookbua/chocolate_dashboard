from model.get_data import GetData

# from service.dashboard_service import DashboardService
from view.show_data import (
    show_filter,
    show_dashboard,
    show_mean_scores,
    show_top_percentage,
    show_descriptors,
    show_superior,
    show_error_message,
)
from service.calculate_data import DataCalculator
import streamlit as st


class DashboardController:
    def __init__(self):
        self.data_model = GetData("Junior_Automation_Engineer_Exercise (1).xlsx")
        self.product_dict = None
        self.processed_data = None

    def load_data(self):
        try:
            codes_df = self.data_model.fetch_data("Product_Codes")
            self.product_dict = self.data_model.product_names_dict(codes_df)

            data_df = self.data_model.fetch_data("Data")
            self.processed_data = self.data_model.process_data(
                data_df, self.product_dict
            )
        except FileNotFoundError:
            show_error_message("The data file could not be found.")
            return False
        except ValueError as e:
            show_error_message(f"Source Data Error: {str(e)}")
            return False
        except Exception:
            show_error_message("Could not load the data file.")
            return False
        return True

    def run(self):
        st.set_page_config(layout="wide")
        if not self.load_data():
            return

        # Display filters
        filter_list = show_filter(all_products=self.product_dict.values())
        print("filter_list:", filter_list, type(filter_list))
        logger.info("Generating dashboard result")
        try:
            calculator = DataCalculator(
                df=self.processed_data, filter_product=filter_list
            )
        except Exception as e:
            show_error_message("Unexpected error occurred after filtering")
            return

        # Display dashboard
        dashboard = show_dashboard()

        # Check empty data
        if calculator.filtered_df.empty:
            self.display_empty_message(dashboard)
        else:
            self.display_results(calculator, dashboard)

    def display_empty_message(self, dashboard):
        message = "No products match the filters"

        for key, placeholder in dashboard.items():
            if "placeholder" in key:
                placeholder.info(message)

    def display_results(self, calculator, dashboard):

        # Mean Score
        try:
            mean_score = calculator.mean_score(
                mean_score_type=dashboard["mean_score_type"]
            )
        except Exception as e:
            show_error_message(
                f"Error occurred while calculating mean score",
                dashboard["mean_placeholder"],
            )
        else:
            show_mean_scores(dashboard["mean_placeholder"], mean_score)

        # Top %
        try:
            top_per = calculator.top_percentage()
        except Exception as e:
            show_error_message(
                f"Error occurred while calculating top percentage",
                dashboard["top_box_placeholder"],
            )
        else:
            show_top_percentage(dashboard["top_box_placeholder"], top_per)

        # Descriptors
        try:
            descriptors = calculator.get_descriptors()
        except Exception as e:
            show_error_message(
                f"Error occurred while calculating descriptors",
                dashboard["descriptors_placeholder"],
            )
        else:
            show_descriptors(dashboard["descriptors_placeholder"], descriptors)

        # Superior
        print("filtered_df", calculator.filtered_df["Product"].nunique())
        try:
            if calculator.filtered_df["Product"].nunique() < 3:
                superior_result = "Cannot generate result: Fewer than 3 products remain after filtering"
            else:
                superior_result = calculator.superior_calculation()
            show_superior(dashboard["superior_placeholder"], superior_result)
        except Exception as e:
            show_error_message(
                f"Error occurred while calculating superior",
                dashboard["superior_placeholder"],
            )
