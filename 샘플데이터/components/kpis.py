"""KPI 카드 컴포넌트."""

from __future__ import annotations

import streamlit as st


def format_currency(value: float) -> str:
    if abs(value) >= 100_000_000:
        return f"{value / 100_000_000:,.1f}억원"
    if abs(value) >= 10_000:
        return f"{value / 10_000:,.0f}만원"
    return f"{value:,.0f}원"


def render_kpi_row(
    total_revenue: float,
    total_order: float,
    total_receivable: float,
    transaction_count: int,
    in_progress_count: int,
    activity_count: int,
) -> None:
    cols = st.columns(6)
    metrics = [
        ("총 매출", format_currency(total_revenue)),
        ("총 수주금액", format_currency(total_order)),
        ("미수금 합계", format_currency(total_receivable)),
        ("거래 건수", f"{transaction_count:,}건"),
        ("진행중 건수", f"{in_progress_count:,}건"),
        ("활동 건수", f"{activity_count:,}건"),
    ]
    for col, (label, value) in zip(cols, metrics):
        col.metric(label, value)
