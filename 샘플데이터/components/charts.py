"""Plotly 차트 함수."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def _format_hover_amount(df: pd.DataFrame, amount_col: str) -> pd.DataFrame:
    result = df.copy()
    result["금액표시"] = result[amount_col].apply(lambda x: f"{x:,.0f}원")
    return result


def quarter_revenue_chart(sales: pd.DataFrame) -> go.Figure:
    grouped = (
        sales.groupby("분기", as_index=False)["매출금액"]
        .sum()
        .sort_values("분기")
    )
    grouped = _format_hover_amount(grouped, "매출금액")

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=grouped["분기"],
            y=grouped["매출금액"],
            name="매출",
            text=grouped["금액표시"],
            textposition="outside",
            hovertemplate="분기: %{x}<br>매출: %{text}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=grouped["분기"],
            y=grouped["매출금액"],
            name="추이",
            mode="lines+markers",
            line=dict(color="#FF6B6B", width=2),
        )
    )
    fig.update_layout(
        title="분기별 매출 추이",
        xaxis_title="분기",
        yaxis_title="매출금액 (원)",
        yaxis_tickformat=",",
        height=400,
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return fig


def status_donut_chart(sales: pd.DataFrame) -> go.Figure:
    grouped = sales.groupby("수주상태", as_index=False).size()
    fig = px.pie(
        grouped,
        names="수주상태",
        values="size",
        hole=0.45,
        title="수주상태 비율",
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(height=400)
    return fig


def region_bar_chart(sales: pd.DataFrame) -> go.Figure:
    grouped = (
        sales.groupby("지역", as_index=False)["매출금액"]
        .sum()
        .sort_values("매출금액", ascending=True)
    )
    fig = px.bar(
        grouped,
        x="매출금액",
        y="지역",
        orientation="h",
        title="지역별 매출",
        labels={"매출금액": "매출금액 (원)", "지역": "지역"},
    )
    fig.update_layout(height=400, xaxis_tickformat=",")
    return fig


def top_n_bar(
    df: pd.DataFrame,
    category_col: str,
    value_col: str,
    title: str,
    n: int = 10,
) -> go.Figure:
    grouped = (
        df.groupby(category_col, as_index=False)[value_col]
        .sum()
        .sort_values(value_col, ascending=False)
        .head(n)
        .sort_values(value_col, ascending=True)
    )
    fig = px.bar(
        grouped,
        x=value_col,
        y=category_col,
        orientation="h",
        title=title,
        labels={value_col: "금액 (원)", category_col: category_col},
    )
    fig.update_layout(height=420, xaxis_tickformat=",")
    return fig


def monthly_revenue_chart(sales: pd.DataFrame) -> go.Figure:
    grouped = (
        sales.groupby("연월", as_index=False)["매출금액"]
        .sum()
        .sort_values("연월")
    )
    fig = px.line(
        grouped,
        x="연월",
        y="매출금액",
        markers=True,
        title="월별 매출 추이",
        labels={"연월": "연월", "매출금액": "매출금액 (원)"},
    )
    fig.update_layout(height=400, yaxis_tickformat=",")
    return fig


def grade_pie_chart(customers: pd.DataFrame) -> go.Figure:
    grouped = customers.groupby("등급", as_index=False).size()
    fig = px.pie(
        grouped,
        names="등급",
        values="size",
        title="고객 등급 분포",
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(height=400)
    return fig


def customer_type_chart(customers: pd.DataFrame) -> go.Figure:
    grouped = (
        customers.groupby("거래처유형", as_index=False)
        .agg(고객수=("거래처ID", "count"), 누적매출=("누적매출", "sum"))
        .sort_values("누적매출", ascending=False)
    )
    fig = px.bar(
        grouped,
        x="거래처유형",
        y="누적매출",
        text="고객수",
        title="거래처유형별 누적매출",
        labels={"누적매출": "누적매출 (원)", "거래처유형": "거래처유형"},
    )
    fig.update_traces(texttemplate="고객 %{text}명", textposition="outside")
    fig.update_layout(height=400, yaxis_tickformat=",")
    return fig


def region_customer_chart(customers: pd.DataFrame) -> go.Figure:
    grouped = customers.groupby("지역", as_index=False).size()
    fig = px.bar(
        grouped,
        x="지역",
        y="size",
        title="지역별 고객 수",
        labels={"size": "고객 수", "지역": "지역"},
    )
    fig.update_layout(height=400)
    return fig


def activity_type_chart(activities: pd.DataFrame) -> go.Figure:
    grouped = activities.groupby("활동유형", as_index=False).size()
    fig = px.bar(
        grouped,
        x="활동유형",
        y="size",
        title="활동유형별 건수",
        labels={"size": "건수", "활동유형": "활동유형"},
    )
    fig.update_layout(height=400)
    return fig


def activity_result_chart(activities: pd.DataFrame) -> go.Figure:
    grouped = activities.groupby("활동결과", as_index=False).size()
    fig = px.pie(
        grouped,
        names="활동결과",
        values="size",
        title="활동결과 비율",
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(height=400)
    return fig


def sales_rep_activity_chart(activities: pd.DataFrame) -> go.Figure:
    grouped = (
        activities.groupby("담당영업", as_index=False)
        .size()
        .sort_values("size", ascending=True)
    )
    fig = px.bar(
        grouped,
        x="size",
        y="담당영업",
        orientation="h",
        title="담당영업별 활동 실적",
        labels={"size": "활동 건수", "담당영업": "담당영업"},
    )
    fig.update_layout(height=400)
    return fig
