"""Operational dashboard based on actual local records."""
import streamlit as st

from operations import read_records


def render_management(t):
    records = read_records()
    if records.empty:
        st.info(t("Add meal records to populate the management dashboard.", "请先填写实际记录以显示管理看板。"))
        return
    total = records[["prepared", "sold", "donated", "staff", "discarded", "unclassified"]].sum()
    a, b, c = st.columns(3)
    a.metric(t("Prepared", "备餐份数"), int(total["prepared"]))
    b.metric(t("Discarded", "丢弃份数"), int(total["discarded"]))
    rate = total["discarded"] / total["prepared"] if total["prepared"] else 0
    c.metric(t("Discard rate", "丢弃率"), f"{rate:.1%}")
    cost = st.number_input(t("Cost per discarded portion", "每份丢弃餐食成本"), min_value=0.0, value=8.0,
                           key="management_cost")
    st.metric(t("Recorded discard cost", "已记录丢弃成本"), f'{total["discarded"] * cost:.2f}')
    daily = records.groupby("date")[["prepared", "sold", "discarded", "unclassified"]].sum()
    st.line_chart(daily)
    st.subheader(t("Discarded by dish", "各菜品丢弃份数"))
    st.bar_chart(records.groupby("dish")["discarded"].sum())
    st.caption(t("Based on saved meal records. Unclassified portions are shown separately.",
                 "数据来自已保存的餐食记录。未分类份数单独展示。"))
