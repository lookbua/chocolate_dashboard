import streamlit as st
from controller.controller import DashboardController

if __name__ == "__main__":
    controller = DashboardController()
    controller.run()
