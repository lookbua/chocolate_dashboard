import streamlit as st
import logging
from utils.logger import setup_logger
from controller.controller import DashboardController

setup_logger()

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    controller = DashboardController()
    controller.run()
