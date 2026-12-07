import streamlit as st
import logging
from utils.logger import setup_logger
from controller.controller import DashboardController

setup_logger()

logger = logging.getLogger(__name__)

DATA_PATH = "data/Junior_Automation_Engineer_Exercise (1).xlsx"

if __name__ == "__main__":
    controller = DashboardController(DATA_PATH)
    controller.run()
