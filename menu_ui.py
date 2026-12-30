import pandas as pd
import streamlit as st

from menu_planning import demo_menu, forecast_menu


def render_menu(t, dates, temperature, method, buffer):
    source = st.radio(t("Menu data", "菜品数据"), ["Demo", "CSV"], key="menu_source", horizontal=True)
    if source == "Demo":
        st.caption(t("Synthetic menu history.", "模拟菜品历史数据。"))
        data = demo_menu()
    else:
        upload = st.file_uploader(t("Upload date, dish, demand, temperature", "上传包含 date、dish、demand、temperature 的 CSV"),
                                  type="csv", key="menu_upload")
        if upload is None:
            return
        try:
            data = pd.read_csv(upload)
        except (ValueError, pd.errors.ParserError) as exc:
            st.error(str(exc))
            return
    try:
        result = forecast_menu(data, dates, temperature, method, buffer)
    except ValueError as exc:
        st.error(str(exc))
        return
    st.dataframe(result, hide_index=True)
    st.bar_chart(result.groupby("dish")["recommended_portions"].sum())
    st.download_button(t("Download menu plan", "下载菜品计划"), result.to_csv(index=False).encode("utf-8-sig"),
                       "menu_plan.csv", "text/csv")
