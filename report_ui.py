import streamlit as st

from reports import markdown_report, weekly_summary


def render_report(t, future, scores, method, buffer, temperature, source):
    weekly = weekly_summary(future)
    st.dataframe(weekly, hide_index=True)
    st.download_button(t("Download weekly CSV", "下载每周汇总 CSV"),
                       weekly.to_csv(index=False).encode("utf-8-sig"), "weekly_plan.csv", "text/csv")
    report = markdown_report(future, scores, method, buffer, temperature, source)
    st.download_button(t("Download report", "下载分析报告"), report.encode("utf-8"),
                       "food_planning_report.md", "text/markdown")
