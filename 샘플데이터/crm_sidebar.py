"""사이드바 필터 (selectbox 전용 — multiselect 미사용)."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import streamlit as st

ALL_LABEL = "전체"


@dataclass
class FilterState:
    years: list[int]
    quarters: list[str]
    regions: list[str]
    customer_types: list[str]
    sales_reps: list[str]
    statuses: list[str]
    product_groups: list[str]


def _to_python(value: object) -> object:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value


def _unique_options(series: pd.Series) -> list:
    values = [_to_python(v) for v in series.dropna().unique()]
    return sorted({v for v in values if v is not None})


def _clear_legacy_widget_state() -> None:
    legacy_keys = [
        "filter_years",
        "filter_quarters",
        "filter_regions",
        "filter_types",
        "filter_reps",
        "filter_statuses",
        "filter_products",
    ]
    for key in legacy_keys:
        st.session_state.pop(key, None)
        i = 0
        while f"{key}_{i}" in st.session_state:
            st.session_state.pop(f"{key}_{i}", None)
            i += 1


def _select_filter(label: str, options: list, key: str) -> list:
    if not options:
        return []

    display = [ALL_LABEL] + [str(o) for o in options]
    picked = st.sidebar.selectbox(label, display, key=f"sb_{key}")

    if picked == ALL_LABEL:
        return list(options)

    for opt in options:
        if str(opt) == picked:
            return [opt]
    return list(options)


def render_filters(sales: pd.DataFrame, activities: pd.DataFrame) -> FilterState:
    _clear_legacy_widget_state()

    st.sidebar.header("필터")
    st.sidebar.caption("항목별 단일 선택 · '전체'는 모든 값")

    years = [int(v) for v in _unique_options(sales["연도"])]
    quarters = [str(v) for v in _unique_options(sales["분기"])]
    regions = [str(v) for v in _unique_options(sales["지역"])]
    customer_types = [str(v) for v in _unique_options(sales["거래처유형"])]
    sales_reps = [str(v) for v in _unique_options(sales["담당영업"])]
    statuses = [str(v) for v in _unique_options(sales["수주상태"])]
    product_groups = [str(v) for v in _unique_options(sales["제품군"])]

    selected_years = _select_filter("연도", years, "years")
    selected_quarters = _select_filter("분기", quarters, "quarters")
    selected_regions = _select_filter("지역", regions, "regions")
    selected_types = _select_filter("거래처유형", customer_types, "types")
    selected_reps = _select_filter("담당영업", sales_reps, "reps")
    selected_statuses = _select_filter("수주상태", statuses, "statuses")
    selected_products = _select_filter("제품군", product_groups, "products")

    st.sidebar.divider()
    if st.sidebar.button("데이터 새로고침", key="btn_refresh"):
        from data_loader import refresh_data

        refresh_data()

    return FilterState(
        years=selected_years,
        quarters=selected_quarters,
        regions=selected_regions,
        customer_types=selected_types,
        sales_reps=selected_reps,
        statuses=selected_statuses,
        product_groups=selected_products,
    )


def apply_sales_filters(sales: pd.DataFrame, filters: FilterState) -> pd.DataFrame:
    sales_year = sales["연도"].apply(_to_python).astype("Int64")
    mask = (
        sales_year.isin(filters.years)
        & sales["분기"].astype(str).isin(filters.quarters)
        & sales["지역"].astype(str).isin(filters.regions)
        & sales["거래처유형"].astype(str).isin(filters.customer_types)
        & sales["담당영업"].astype(str).isin(filters.sales_reps)
        & sales["수주상태"].astype(str).isin(filters.statuses)
        & sales["제품군"].astype(str).isin(filters.product_groups)
    )
    return sales[mask].copy()


def apply_activity_filters(activities: pd.DataFrame, filters: FilterState) -> pd.DataFrame:
    activity_year = activities["연도"].apply(_to_python).astype("Int64")
    mask = activity_year.isin(filters.years)
    if filters.sales_reps:
        mask &= activities["담당영업"].astype(str).isin(filters.sales_reps)
    return activities[mask].copy()
