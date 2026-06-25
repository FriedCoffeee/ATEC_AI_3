"""CRM CSV 데이터 로드 및 전처리."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).parent

CSV_FILES = {
    "customers": BASE_DIR / "customer_data.csv",
    "sales": BASE_DIR / "sales_data.csv",
    "activities": BASE_DIR / "activity_data.csv",
}


def get_file_mtime() -> float:
    missing = [path.name for path in CSV_FILES.values() if not path.exists()]
    if missing:
        raise FileNotFoundError(f"CSV 파일이 없습니다: {', '.join(missing)}")
    return max(path.stat().st_mtime for path in CSV_FILES.values())


@st.cache_data(show_spinner="데이터 로딩 중...")
def load_crm_data(file_mtime: float) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    customers = pd.read_csv(CSV_FILES["customers"], encoding="utf-8-sig")
    sales = pd.read_csv(CSV_FILES["sales"], encoding="utf-8-sig")
    activities = pd.read_csv(CSV_FILES["activities"], encoding="utf-8-sig")

    customers = _preprocess_customers(customers)
    sales = _preprocess_sales(sales)
    activities = _preprocess_activities(activities)

    return customers, sales, activities


def _preprocess_customers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["첫거래일"] = pd.to_datetime(df["첫거래일"], errors="coerce")
    df["누적매출"] = pd.to_numeric(df["누적매출"], errors="coerce").fillna(0)
    return df


def _preprocess_sales(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["수주일"] = pd.to_datetime(df["수주일"], errors="coerce")
    df["납품일"] = pd.to_datetime(df["납품일"], errors="coerce")

    for col in ("수주금액", "매출금액", "미수금"):
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["연도"] = df["수주일"].dt.year
    df["월"] = df["수주일"].dt.month
    df["연월"] = df["수주일"].dt.to_period("M").astype(str)

    return df


def _preprocess_activities(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["활동일"] = pd.to_datetime(df["활동일"], errors="coerce")
    df["연도"] = df["활동일"].dt.year
    return df


def merge_customer_info(
    df: pd.DataFrame,
    customers: pd.DataFrame,
    on: str = "거래처명",
) -> pd.DataFrame:
    customer_cols = ["거래처명", "거래처유형", "지역", "등급", "담당자명"]
    available = [c for c in customer_cols if c in customers.columns]
    merge_cols = [c for c in available if c not in df.columns or c == on]

    if on in df.columns and len(merge_cols) > 1:
        return df.merge(customers[merge_cols].drop_duplicates(subset=[on]), on=on, how="left")
    return df


def refresh_data() -> None:
    st.cache_data.clear()
    st.rerun()
