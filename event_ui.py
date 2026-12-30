import pandas as pd
import streamlit as st

from event_forecast import demo_events, event_data, event_evaluation, event_predict


def render_events(t, dates, temperature):
    st.caption(t("Mark known holidays or campus events with event=1, ordinary days with event=0.",
                 "节假日或校园活动日填 event=1，普通日期填 event=0。"))
    upload = st.file_uploader(t("Optional event history CSV", "可选上传活动历史 CSV"),
                              type="csv", key="event_upload")
    try:
        history = event_data(pd.read_csv(upload)) if upload is not None else demo_events()
        if pd.Timestamp(dates[0]) <= history["date"].max():
            st.warning(t("Choose a forecast start after the event history.", "请选择晚于活动历史数据的预测日期。"))
            return
        event_days = st.multiselect(t("Forecast dates with events", "有活动的预测日期"),
                                    list(dates.date), key="event_days")
        flags = [int(day in event_days) for day in dates.date]
        prediction = event_predict(history, dates, [temperature] * len(dates), flags)
        st.dataframe(pd.DataFrame({"date": dates, "event": flags, "predicted_demand": prediction.round(1)}),
                     hide_index=True)
        scores = event_evaluation(history)
        st.caption(f"Holdout MAE: {scores['MAE']:.2f} | RMSE: {scores['RMSE']:.2f}")
        if upload is None:
            st.caption(t("Demo events and their effects are synthetic.", "示例活动及其影响为模拟数据。"))
    except (ValueError, pd.errors.ParserError) as exc:
        st.error(str(exc))
