import streamlit as st
import logging
from utils.logger import setup_logger
from controller.controller import DashboardController
from view.show_data import configure_page, create_app_area, show_fatal_error

setup_logger()

logger = logging.getLogger(__name__)

DATA_PATH = "data/Junior_Automation_Engineer_Exercise (1).xlsx"

if __name__ == "__main__":
    configure_page()
    app_area = st.empty()
    app_area = create_app_area()

    try:
        with app_area.container():
            controller = DashboardController(DATA_PATH)
            controller.run()
    except Exception:
        logger.exception("Unhandled error in dashboard")
        show_fatal_error(
            app_area, "Sorry, something went wrong. Please contact support."
        )
