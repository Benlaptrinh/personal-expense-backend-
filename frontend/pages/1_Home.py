import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from utils.logger import FrontendLogger


def render() -> None:
    st.title("🏠 Overview")
    FrontendLogger.info("Home page loaded")
    st.write("High-level statistics and quick links will be shown here.")


if __name__ == "__main__":
    render()


