from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.utils.api_client import api_get


def render() -> None:
    st.title("📊 Statistics")

    token = st.session_state.get("access_token")
    if not token:
        st.info("Vui lòng đăng nhập để xem thống kê.")
        return

    col1, col2 = st.columns(2)
    with col1:
        start_date: date | None = st.date_input("Từ ngày", value=None)
    with col2:
        end_date: date | None = st.date_input("Đến ngày", value=None)

    params: dict[str, str] = {}
    if start_date:
        params["start_date"] = start_date.isoformat()
    if end_date:
        params["end_date"] = end_date.isoformat()

    # Tổng chi tiêu
    total_data = api_get("/statistics/total", token=token, params=params)
    st.metric("Tổng chi tiêu", f"{total_data['total']:.0f} VND")

    # By category -> pie chart
    by_cat = api_get("/statistics/by-category", token=token, params=params)
    if by_cat:
        df_cat = pd.DataFrame(by_cat)
        fig_pie = px.pie(df_cat, values="total", names="category", title="Chi tiêu theo danh mục")
        st.plotly_chart(fig_pie, use_container_width=True)

    # Trend -> line chart
    trend = api_get("/statistics/trend", token=token, params=params)
    if trend:
        df_trend = pd.DataFrame(trend)
        fig_line = px.line(df_trend, x="date", y="total", markers=True, title="Xu hướng chi tiêu theo ngày")
        st.plotly_chart(fig_line, use_container_width=True)

    # Monthly report table
    monthly = api_get("/statistics/monthly-report", token=token)
    if monthly:
        df_month = pd.DataFrame(monthly)
        st.subheader("Báo cáo theo tháng")
        st.dataframe(df_month)


if __name__ == "__main__":
    render()

