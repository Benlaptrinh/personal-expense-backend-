import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date
from typing import Optional

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.api_client import api_get
from utils.logger import FrontendLogger

def render() -> None:
    st.title("📊 Statistics")
    FrontendLogger.info("Statistics page loaded")

    token = st.session_state.get("access_token")
    if not token:
        FrontendLogger.warning("User not logged in - showing login prompt")
        st.info("Vui lòng đăng nhập để xem thống kê.")
        return

    FrontendLogger.debug("User is logged in", {"has_token": bool(token)})

    col1, col2 = st.columns(2)
    with col1:
        start_date: Optional[date] = st.date_input("Từ ngày", value=None)
    with col2:
        end_date: Optional[date] = st.date_input("Đến ngày", value=None)

    params: dict[str, str] = {}
    if start_date:
        params["start_date"] = start_date.isoformat()
    if end_date:
        params["end_date"] = end_date.isoformat()

    FrontendLogger.info("Loading statistics from backend", {"params": params})

    # Tổng chi tiêu
    try:
        FrontendLogger.debug("Fetching total statistics")
        total_data = api_get("/statistics/total", token=token, params=params)
        FrontendLogger.info("Total statistics loaded", {"total": total_data.get("total")})
        st.metric("Tổng chi tiêu", f"{total_data['total']:.0f} VND")
    except Exception as exc:  # noqa: BLE001
        FrontendLogger.error("Failed to load total statistics", error=exc)
        st.error(f"Lỗi tải tổng chi tiêu: {exc}")

    # By category -> pie chart
    try:
        FrontendLogger.debug("Fetching category statistics")
        by_cat = api_get("/statistics/by-category", token=token, params=params)
        if by_cat:
            FrontendLogger.info("Category statistics loaded", {"count": len(by_cat)})
            df_cat = pd.DataFrame(by_cat)
            fig_pie = px.pie(df_cat, values="total", names="category", title="Chi tiêu theo danh mục")
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            FrontendLogger.info("No category statistics available")
    except Exception as exc:  # noqa: BLE001
        FrontendLogger.error("Failed to load category statistics", error=exc)
        st.error(f"Lỗi tải thống kê theo danh mục: {exc}")

    # Trend -> line chart
    try:
        FrontendLogger.debug("Fetching trend statistics")
        trend = api_get("/statistics/trend", token=token, params=params)
        if trend:
            FrontendLogger.info("Trend statistics loaded", {"count": len(trend)})
            df_trend = pd.DataFrame(trend)
            fig_line = px.line(df_trend, x="date", y="total", markers=True, title="Xu hướng chi tiêu theo ngày")
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            FrontendLogger.info("No trend statistics available")
    except Exception as exc:  # noqa: BLE001
        FrontendLogger.error("Failed to load trend statistics", error=exc)
        st.error(f"Lỗi tải xu hướng chi tiêu: {exc}")

    # Monthly report table
    try:
        FrontendLogger.debug("Fetching monthly report")
        monthly = api_get("/statistics/monthly-report", token=token)
        if monthly:
            FrontendLogger.info("Monthly report loaded", {"count": len(monthly)})
            df_month = pd.DataFrame(monthly)
            st.subheader("Báo cáo theo tháng")
            st.dataframe(df_month)
        else:
            FrontendLogger.info("No monthly report available")
    except Exception as exc:  # noqa: BLE001
        FrontendLogger.error("Failed to load monthly report", error=exc)
        st.error(f"Lỗi tải báo cáo theo tháng: {exc}")


if __name__ == "__main__":
    render()

