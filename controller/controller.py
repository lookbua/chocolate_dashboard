from model.get_data import GetData

# from service.dashboard_service import DashboardService
from view.show_data import (
    show_filter,
    show_dashboard,
    show_top_percentage,
    show_descriptors,
    show_superior,
)
from service.calculate_data import DataCalculator
import streamlit as st


class DashboardController:
    def __init__(self):
        self.data_model = GetData("Junior_Automation_Engineer_Exercise (1).xlsx")
        self.product_dict = self.data_model.product_names_dict(
            self.data_model.fetch_data("Product_Codes")
        )
        self.processed_data = self.data_model.process_data(
            self.data_model.fetch_data("Data"), self.product_dict
        )

    def run(self):
        st.set_page_config(layout="wide")

        # Display filters
        filter_list = show_filter(all_products=self.product_dict.values())
        print("filter_list:", filter_list, type(filter_list))

        # Display dashboard
        dashboard = show_dashboard()
        calculator = DataCalculator(df=self.processed_data, filter_product=filter_list)

        # Check filtered data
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
        mean_score = calculator.mean_score(mean_score_type=dashboard["mean_score_type"])
        dashboard["mean_placeholder"].metric("Mean Value", mean_score)

        # Top %
        top_per = calculator.top_percentage()
        print("top_per", top_per, type(top_per))
        show_top_percentage(dashboard["top_box_placeholder"], top_per)

        # Descriptors
        descriptors = calculator.get_descriptors()
        print("descriptors", descriptors, type(descriptors))
        show_descriptors(dashboard["descriptors_placeholder"], descriptors)

        # Superior
        print("filtered_df", calculator.filtered_df["Product"].nunique())
        if calculator.filtered_df["Product"].nunique() < 3:
            superior_result = (
                "Cannot generate result: Fewer than 3 products remain after filtering"
            )
        else:
            superior_result = calculator.superior_calculation()
        show_superior(dashboard["superior_placeholder"], superior_result)
