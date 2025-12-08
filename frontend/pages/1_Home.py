import streamlit as st

from frontend.utils.logger import FrontendLogger


def render() -> None:
    st.title("🏠 Overview")
    FrontendLogger.info("Home page loaded")
    st.write("High-level statistics and quick links will be shown here.")


if __name__ == "__main__":
    render()


