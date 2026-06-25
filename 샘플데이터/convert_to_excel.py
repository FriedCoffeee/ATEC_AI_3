"""CSV CRM 데이터를 Excel(crm_data.xlsx)로 변환합니다."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).parent
OUTPUT_FILE = BASE_DIR / "crm_data.xlsx"

SHEETS = {
    "고객": {
        "csv": "customer_data.csv",
        "date_cols": ["첫거래일"],
    },
    "매출": {
        "csv": "sales_data.csv",
        "date_cols": ["수주일", "납품일"],
    },
    "활동": {
        "csv": "activity_data.csv",
        "date_cols": ["활동일"],
    },
}


def convert() -> None:
    with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
        for sheet_name, config in SHEETS.items():
            csv_path = BASE_DIR / config["csv"]
            df = pd.read_csv(csv_path, encoding="utf-8-sig")

            for col in config["date_cols"]:
                if col in df.columns:
                    df[col] = pd.to_datetime(df[col], errors="coerce")

            df.to_excel(writer, sheet_name=sheet_name, index=False)

    print(f"변환 완료: {OUTPUT_FILE}")


if __name__ == "__main__":
    convert()
