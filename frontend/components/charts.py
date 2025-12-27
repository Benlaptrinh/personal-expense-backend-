"""
Reusable chart components using Plotly.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def create_pie_chart(data: dict, title: str = "Expense by Category") -> go.Figure:
    """Create donut pie chart from category data."""
    if not data:
        # Return empty chart
        fig = go.Figure()
        fig.add_annotation(text="No data available", xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(title=title, height=400)
        return fig

    df = pd.DataFrame(list(data.items()), columns=["Category", "Amount"])

    fig = px.pie(
        df,
        values="Amount",
        names="Category",
        title=title,
        hole=0.4,  # Donut chart
        color_discrete_sequence=px.colors.qualitative.Set3,
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hovertemplate="<b>%{label}</b><br>Amount: %{value:,.0f} VND<br>Percent: %{percent}<extra></extra>",
    )

    fig.update_layout(
        showlegend=True,
        height=400,
        margin=dict(t=50, b=50, l=50, r=50),
        font=dict(size=12),
    )

    return fig


def create_line_chart(data: list[dict], title: str = "Expense Trend", x_col: str = "date", y_col: str = "total") -> go.Figure:
    """Create line chart with markers from trend data."""
    if not data:
        fig = go.Figure()
        fig.add_annotation(text="No data available", xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(title=title, height=400)
        return fig

    df = pd.DataFrame(data)
    if x_col in df.columns:
        df[x_col] = pd.to_datetime(df[x_col])

    fig = px.line(
        df,
        x=x_col,
        y=y_col,
        title=title,
        markers=True,
        labels={y_col: "Amount (VND)", x_col: "Date"},
    )

    fig.update_traces(
        line=dict(color="#FF6B6B", width=3),
        marker=dict(size=8, color="#FF6B6B"),
    )

    fig.update_layout(
        hovermode="x unified",
        height=400,
        font=dict(size=12),
    )

    return fig


def create_bar_chart(data: dict, title: str = "Expense by Category", orientation: str = "v") -> go.Figure:
    """Create bar chart from category data."""
    if not data:
        fig = go.Figure()
        fig.add_annotation(text="No data available", xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(title=title, height=400)
        return fig

    df = pd.DataFrame(list(data.items()), columns=["Category", "Amount"])

    if orientation == "h":
        fig = px.bar(
            df,
            x="Amount",
            y="Category",
            title=title,
            orientation="h",
            labels={"Amount": "Amount (VND)", "Category": "Category"},
            color="Amount",
            color_continuous_scale="Blues",
        )
    else:
        fig = px.bar(
            df,
            x="Category",
            y="Amount",
            title=title,
            labels={"Amount": "Amount (VND)", "Category": "Category"},
            color="Amount",
            color_continuous_scale="Blues",
        )

    fig.update_traces(
        hovertemplate="<b>%{x if orientation == 'v' else y}</b><br>Amount: %{y if orientation == 'v' else x:,.0f} VND<extra></extra>",
    )

    fig.update_layout(
        height=400,
        font=dict(size=12),
        showlegend=False,
    )

    return fig


def create_heatmap_calendar(data: list[dict]) -> go.Figure:
    """Create calendar heatmap from daily expense data."""
    if not data:
        fig = go.Figure()
        fig.add_annotation(text="No data available", xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(title="Expense Calendar Heatmap", height=400)
        return fig

    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    # Pivot for heatmap
    pivot_df = df.pivot_table(values="total", index="day", columns="month", aggfunc="sum", fill_value=0)

    fig = px.imshow(
        pivot_df,
        labels=dict(x="Month", y="Day", color="Amount (VND)"),
        title="Expense Calendar Heatmap",
        color_continuous_scale="YlOrRd",
        aspect="auto",
    )

    fig.update_layout(height=600, font=dict(size=12))

    return fig

