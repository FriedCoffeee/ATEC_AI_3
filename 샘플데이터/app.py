"""CRM 영업 대시보드 - Streamlit 앱."""

from __future__ import annotations

from streamlit_patch import apply_streamlit_patch

apply_streamlit_patch()

import streamlit as st

from components.charts import (
    activity_result_chart,
    activity_type_chart,
    customer_type_chart,
    grade_pie_chart,
    monthly_revenue_chart,
    quarter_revenue_chart,
    region_bar_chart,
    region_customer_chart,
    sales_rep_activity_chart,
    status_donut_chart,
    top_n_bar,
)
from components.filters import apply_activity_filters, apply_sales_filters, render_filters
from components.kpis import format_currency, render_kpi_row
from data_loader import get_file_mtime, load_crm_data, merge_customer_info


def _generate_insights(
    filtered_sales,
    filtered_activities,
    customers,
    sales_with_grade,
) -> list[str]:
    insights: list[str] = []

    quarter_rev = filtered_sales.groupby("분기")["매출금액"].sum().sort_index()
    if len(quarter_rev) >= 2:
        last_q = quarter_rev.iloc[-1]
        prev_q = quarter_rev.iloc[-2]
        if prev_q > 0:
            change = (last_q - prev_q) / prev_q * 100
            direction = "증가" if change >= 0 else "감소"
            insights.append(
                f"최근 분기({quarter_rev.index[-1]}) 매출은 전분기 대비 {abs(change):.1f}% {direction}했습니다 "
                f"({format_currency(prev_q)} → {format_currency(last_q)})."
            )

    total_count = len(filtered_sales)
    if total_count > 0:
        cancel_rate = (filtered_sales["수주상태"] == "취소").sum() / total_count * 100
        total_revenue = filtered_sales["매출금액"].sum()
        receivable = filtered_sales["미수금"].sum()
        receivable_rate = receivable / total_revenue * 100 if total_revenue > 0 else 0
        insights.append(f"취소율은 {cancel_rate:.1f}%입니다.")
        if receivable_rate > 10:
            insights.append(
                f"미수금 비율이 {receivable_rate:.1f}%로 높습니다. "
                f"미수금 합계 {format_currency(receivable)}을 점검하세요."
            )
        else:
            insights.append(f"미수금 비율은 {receivable_rate:.1f}%로 양호한 수준입니다.")

    positive_acts = (filtered_activities["활동결과"] == "긍정").sum()
    completed = (filtered_sales["수주상태"] == "완료").sum()
    if positive_acts > 0:
        conversion = completed / positive_acts * 100
        insights.append(
            f"긍정 활동 {positive_acts}건 대비 완료 수주 {completed}건, "
            f"전환율 약 {conversion:.1f}%입니다."
        )

    if "등급" in sales_with_grade.columns and filtered_sales["매출금액"].sum() > 0:
        vip_rev = sales_with_grade[sales_with_grade["등급"] == "VIP"]["매출금액"].sum()
        total_rev = filtered_sales["매출금액"].sum()
        vip_share = vip_rev / total_rev * 100
        insights.append(f"VIP 고객 매출 집중도는 {vip_share:.1f}%입니다.")

    region_rev = filtered_sales.groupby("지역")["매출금액"].sum().sort_values(ascending=False)
    if len(region_rev) >= 2:
        top_region = region_rev.index[0]
        bottom_region = region_rev.index[-1]
        insights.append(
            f"지역별 매출 1위는 {top_region}({format_currency(region_rev.iloc[0])}), "
            f"최하위는 {bottom_region}({format_currency(region_rev.iloc[-1])})입니다."
        )

    product_rev = filtered_sales.groupby("제품군")["매출금액"].sum().sort_values(ascending=False)
    if len(product_rev) >= 2:
        top_product = product_rev.index[0]
        insights.append(
            f"제품군별 매출 1위는 {top_product}({format_currency(product_rev.iloc[0])})입니다."
        )

    if not insights:
        insights.append("선택한 필터 조건에 해당하는 데이터가 없습니다. 필터를 조정해 보세요.")

    return insights


st.set_page_config(page_title="CRM 영업 대시보드", layout="wide", page_icon="📊")

st.title("CRM 영업 대시보드")
st.caption("CSV CRM 데이터 · 필터 v3 (selectbox) · Python 3.14 패치 적용")

file_mtime = get_file_mtime()
customers, sales, activities = load_crm_data(file_mtime)

filters = render_filters(sales, activities)
filtered_sales = apply_sales_filters(sales, filters)
filtered_activities = apply_activity_filters(activities, filters)

sales_with_grade = merge_customer_info(filtered_sales, customers)

tab_overview, tab_sales, tab_customers, tab_activities, tab_insights = st.tabs(
    ["종합 현황", "매출 분석", "고객 분석", "영업 활동", "인사이트"]
)

with tab_overview:
    render_kpi_row(
        total_revenue=filtered_sales["매출금액"].sum(),
        total_order=filtered_sales["수주금액"].sum(),
        total_receivable=filtered_sales["미수금"].sum(),
        transaction_count=len(filtered_sales),
        in_progress_count=(filtered_sales["수주상태"] == "진행중").sum(),
        activity_count=len(filtered_activities),
    )

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(quarter_revenue_chart(filtered_sales), use_container_width=True)
    with col2:
        st.plotly_chart(status_donut_chart(filtered_sales), use_container_width=True)

    st.plotly_chart(region_bar_chart(filtered_sales), use_container_width=True)

with tab_sales:
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(
            top_n_bar(filtered_sales, "제품군", "매출금액", "제품군별 매출 Top 10"),
            use_container_width=True,
        )
    with col2:
        st.plotly_chart(
            top_n_bar(filtered_sales, "담당영업", "매출금액", "담당영업별 매출 Top 10"),
            use_container_width=True,
        )

    st.plotly_chart(monthly_revenue_chart(filtered_sales), use_container_width=True)

    st.subheader("미수금 Top 거래처")
    receivable = (
        filtered_sales[filtered_sales["미수금"] > 0]
        .groupby("거래처명", as_index=False)["미수금"]
        .sum()
        .sort_values("미수금", ascending=False)
        .head(10)
    )
    if receivable.empty:
        st.info("미수금이 있는 거래처가 없습니다.")
    else:
        receivable["미수금"] = receivable["미수금"].apply(lambda x: f"{x:,.0f}원")
        st.dataframe(receivable, use_container_width=True, hide_index=True)

    st.subheader("거래 상세")
    display_cols = [
        "거래ID",
        "거래처명",
        "거래처유형",
        "지역",
        "담당영업",
        "제품군",
        "수주일",
        "수주금액",
        "매출금액",
        "미수금",
        "수주상태",
        "분기",
    ]
    st.dataframe(
        filtered_sales[display_cols].sort_values("수주일", ascending=False),
        use_container_width=True,
        hide_index=True,
    )

with tab_customers:
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(grade_pie_chart(customers), use_container_width=True)
    with col2:
        st.plotly_chart(customer_type_chart(customers), use_container_width=True)

    st.plotly_chart(region_customer_chart(customers), use_container_width=True)

    st.subheader("누적매출 Top 10 고객")
    top_customers = customers.nlargest(10, "누적매출")[
        ["거래처명", "거래처유형", "지역", "등급", "담당자명", "누적매출"]
    ].copy()
    top_customers["누적매출"] = top_customers["누적매출"].apply(format_currency)
    st.dataframe(top_customers, use_container_width=True, hide_index=True)

with tab_activities:
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(activity_type_chart(filtered_activities), use_container_width=True)
    with col2:
        st.plotly_chart(activity_result_chart(filtered_activities), use_container_width=True)

    st.plotly_chart(sales_rep_activity_chart(filtered_activities), use_container_width=True)

    st.subheader("최근 활동 20건")
    recent = filtered_activities.sort_values("활동일", ascending=False).head(20)
    st.dataframe(
        recent[["활동ID", "거래처명", "담당영업", "활동유형", "활동일", "활동결과", "다음액션"]],
        use_container_width=True,
        hide_index=True,
    )

with tab_insights:
    st.subheader("자동 인사이트")
    insights = _generate_insights(filtered_sales, filtered_activities, customers, sales_with_grade)
    for insight in insights:
        st.info(insight)
