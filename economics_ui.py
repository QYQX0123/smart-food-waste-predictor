import streamlit as st

from economics import compare_costs


def render_costs(t, validation, buffer, method):
    a, b = st.columns(2)
    unit = a.number_input(t("Cost per surplus portion", "每份剩余成本"), min_value=0.0, value=8.0)
    shortage = b.number_input(t("Penalty per unmet portion", "每份缺餐估计损失"), min_value=0.0, value=12.0)
    table, difference = compare_costs(validation, buffer, unit, shortage, method)
    st.dataframe(table, hide_index=True)
    st.metric(t("Estimated saving versus weekday average", "相对同星期均值的估计节省"), f"{difference:.2f}")
    st.caption(t("Uses the same buffer for both methods on the holdout. Negative savings mean higher estimated cost. "
                 "Enter costs in one consistent currency.",
                 "两种方法使用相同余量比较留出数据。节省为负表示估计成本更高。请使用同一种货币填写成本。"))
