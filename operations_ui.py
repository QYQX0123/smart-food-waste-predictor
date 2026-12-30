"""Interface for local canteen operations."""
from datetime import date

import streamlit as st

from operations import read_records, save_record


def render_records(t):
    st.subheader(t("Actual meal records", "实际浪费记录"))
    st.caption(t("Record how prepared portions were used. Saving the same date and dish updates the record.",
                 "记录备餐的去向。同一日期和菜品再次保存时会更新原记录。"))
    with st.form("meal_record"):
        day = st.date_input(t("Date", "日期"), value=date.today())
        dish = st.text_input(t("Dish name", "菜品名称"))
        columns = st.columns(3)
        prepared = columns[0].number_input(t("Prepared", "备餐份数"), min_value=0, step=1)
        sold = columns[1].number_input(t("Sold", "售出份数"), min_value=0, step=1)
        donated = columns[2].number_input(t("Donated", "捐赠份数"), min_value=0, step=1)
        staff = columns[0].number_input(t("Staff meals", "员工餐份数"), min_value=0, step=1)
        discarded = columns[1].number_input(t("Discarded", "丢弃份数"), min_value=0, step=1)
        submitted = st.form_submit_button(t("Save or update record", "保存或更新记录"))
    if submitted:
        try:
            save_record(day, dish, prepared, sold, donated, staff, discarded)
            st.success(t("Record saved locally.", "记录已保存在本机。"))
        except ValueError:
            st.error(t("Enter a dish and check that all uses fit within the prepared quantity.",
                       "请填写菜品名称，并确认各去向份数之和不超过备餐份数。"))
    records = read_records()
    if records.empty:
        st.info(t("No meal records yet.", "暂无实际记录。"))
        return
    st.dataframe(records, hide_index=True)
    st.caption(t("Unclassified portions have no recorded destination. Discard rate is discarded divided by prepared.",
                 "未分类份数尚未记录去向。丢弃率为丢弃份数除以备餐份数。"))
    st.download_button(t("Download records", "下载记录"), records.to_csv(index=False).encode("utf-8-sig"),
                       "meal_records.csv", "text/csv")
