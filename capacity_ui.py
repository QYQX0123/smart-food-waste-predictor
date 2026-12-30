import streamlit as st

from capacity import apply_capacity


def render_capacity(t, future):
    limit = st.number_input(t("Maximum portions per day", "每日最大备餐份数"), min_value=0,
                            value=max(1, int(future["recommended_portions"].max())))
    result = apply_capacity(future, limit)
    st.dataframe(result, hide_index=True)
    st.metric(t("Forecast demand above capacity", "预测需求超出产能"), f'{result["forecast_gap"].sum():.1f}')
    st.download_button(t("Download capacity plan", "下载产能计划"),
                       result.to_csv(index=False).encode("utf-8-sig"), "capacity_plan.csv", "text/csv")
