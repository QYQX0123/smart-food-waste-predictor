import streamlit as st

from data_quality import quality_summary


def render_quality(t, data):
    result = quality_summary(data)
    a, b, c = st.columns(3)
    a.metric(t("Missing calendar days", "缺失日期数"), result["missing_days"])
    b.metric(t("Zero demand days", "零需求天数"), result["zero_demand"])
    c.metric(t("Unusual demand rows", "需求异常行数"), len(result["outliers"]))
    st.subheader(t("Gaps ending on date", "日期缺口结束位置"))
    st.dataframe(result["gap_end_dates"], hide_index=True)
    st.subheader(t("Demand values outside the IQR bounds", "超出四分位距范围的需求"))
    st.dataframe(result["outliers"], hide_index=True)
    st.caption(t("Flags are prompts for review. A holiday or closure can explain an unusual value.",
                 "标记用于提醒检查。节假日或停业可能解释异常值。"))
