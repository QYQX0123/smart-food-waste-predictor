from datetime import timedelta

import pandas as pd
import streamlit as st

from forecasting import (evaluate, forecast, load_sample, prepare_data, preparation,
                         scenario)
from operations_ui import render_records
from menu_ui import render_menu
from economics_ui import render_costs
from event_ui import render_events
from uncertainty_ui import render_uncertainty
from report_ui import render_report
from management_ui import render_management
from capacity_ui import render_capacity
from quality_ui import render_quality

st.set_page_config(page_title="Food Demand Planner", page_icon="🍽️", layout="wide")
language = st.sidebar.radio("Language / 语言", ["English", "中文"])


def t(en, zh):
    return zh if language == "中文" else en


st.title(t("Food Demand and Waste Planner", "食品需求与浪费规划助手"))
st.write(t("Explore daily demand forecasts and the trade-off between surplus and shortages.",
           "预测每日食品需求，比较备餐过量和供应不足的情况。"))
st.sidebar.header(t("Data source", "数据来源"))
source = st.sidebar.radio(t("Choose data", "选择数据"), ["Demo", "CSV"])
uploaded = None
if source == "CSV":
    uploaded = st.sidebar.file_uploader(t("Upload daily CSV", "上传每日数据 CSV"), type=["csv"])
    st.sidebar.caption(t("Columns: date (YYYY-MM-DD), demand (portions), temperature (°C).",
                         "列名为 date（日期）、demand（需求份数）、temperature（摄氏温度）。"))
    if uploaded is None:
        st.info(t("Upload a CSV or choose Demo.", "请上传 CSV 或选择示例数据。"))
        st.stop()
try:
    data = prepare_data(pd.read_csv(uploaded)) if uploaded is not None else load_sample()
except (ValueError, OSError, pd.errors.ParserError) as exc:
    st.error(str(exc))
    st.stop()

if source == "Demo":
    st.info(t("Demo data is synthetic and reproducible. It does not describe a real canteen.",
              "示例数据为可复现的模拟数据，不代表真实食堂。"))

validation, scores = evaluate(data)
methods = ["Ridge", "Weekday average"]
best = min(methods, key=lambda name: scores[name]["MAE"])
st.sidebar.header(t("Planning settings", "规划设置"))
method = st.sidebar.selectbox(t("Forecast method", "预测方法"), methods,
    index=methods.index(best),
    format_func=lambda x: t("Ridge regression", "岭回归") if x == "Ridge" else t("Weekday average", "同星期均值"))
buffer = st.sidebar.slider(t("Preparation buffer (%)", "备餐余量（%）"), 0, 30, 5)
last_day = data["date"].max().date()
first_day = last_day + timedelta(days=1)
start = st.sidebar.date_input(t("Forecast start", "预测开始日期"), value=first_day,
                              min_value=first_day, max_value=last_day + timedelta(days=90))
horizon = st.sidebar.slider(t("Forecast days", "预测天数"), 1, 14, 7)
temperature = st.sidebar.number_input(t("Scenario temperature (°C)", "假设温度（°C）"),
                                      min_value=-65.0, max_value=65.0,
                                      value=float(round(data["temperature"].tail(7).mean(), 1)), step=0.5)
st.sidebar.caption(t("Temperature is a user supplied scenario for all forecast days.",
                     "预测期每天采用你填写的假设温度。"))
dates = pd.date_range(start, periods=horizon, freq="D")
predicted = forecast(data, dates, [temperature] * horizon, method)
future = pd.DataFrame({"date": dates, "predicted_demand": predicted.round(1),
                       "recommended_portions": preparation(predicted, buffer)})

overview, plan, evaluation = st.tabs([t("Overview", "数据概览"), t("Preparation plan", "备餐计划"),
                                     t("Model evaluation", "模型评估")])
with overview:
    a, b, c = st.columns(3)
    a.metric(t("Observed days", "历史天数"), len(data))
    b.metric(t("Average demand", "平均需求"), f'{data["demand"].mean():.1f}')
    c.metric(t("Latest date", "最近日期"), str(last_day))
    st.subheader(t("Historical demand", "历史需求"))
    st.line_chart(data.set_index("date")["demand"].tail(90))
    st.dataframe(data.tail(30), hide_index=True)
    st.download_button(t("Download data CSV", "下载数据 CSV"), data.to_csv(index=False).encode("utf-8-sig"),
                       "daily_demand.csv", "text/csv")

with plan:
    st.subheader(t("Recommended preparation", "建议备餐量"))
    a, b = st.columns(2)
    a.metric(t("Forecast demand (total)", "预测需求合计"), f'{predicted.sum():.0f}')
    b.metric(t("Recommended portions", "建议备餐总份数"), int(future["recommended_portions"].sum()))
    st.line_chart(future.set_index("date")[["predicted_demand", "recommended_portions"]])
    st.dataframe(future, hide_index=True)
    st.download_button(t("Download plan CSV", "下载计划 CSV"), future.to_csv(index=False).encode("utf-8-sig"),
                       "preparation_plan.csv", "text/csv")
    st.caption(t("Recommendations round up the forecast plus the selected buffer.",
                 "建议份数为预测需求加上所选余量后向上取整。"))

with evaluation:
    st.subheader(t("Chronological holdout", "按时间划分的留出评估"))
    st.write(t("Both methods are evaluated on the last 28 rows using earlier data only.",
               "两种方法均使用更早的数据训练，最后 28 行用于评估。"))
    st.dataframe(pd.DataFrame([{"method": name, **scores[name]} for name in methods]), hide_index=True)
    st.caption(t("MAE and RMSE are measured in portions. Lower values indicate smaller errors.",
                 "MAE 和 RMSE 的单位为份，数值越低表示误差越小。"))
    st.line_chart(validation.set_index("date")[["demand", *methods]])
    st.subheader(t("Historical preparation scenario", "历史备餐情景"))
    rows = []
    for name in methods:
        outcome = scenario(validation["demand"], validation[name], buffer)
        rows.append({"method": name, "surplus": float(outcome["surplus"].sum()),
                     "shortage": float(outcome["shortage"].sum())})
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.caption(t("Surplus and shortage are simulated portions under the selected buffer. "
                 "Actual food waste depends on kitchen operations and is not measured here.",
                 "余量和缺口为所选备餐余量下的模拟份数。实际食物浪费还取决于厨房运营，本项目未测量实际浪费。"))

with st.expander(t("Meal operations", "食堂运营")):
    render_records(t)

with st.expander(t("Multi dish forecasting", "多菜品预测")):
    render_menu(t, dates, temperature, method, buffer)

with st.expander(t("Cost and waste comparison", "成本与减废效果对比")):
    render_costs(t, validation, buffer, method)

with st.expander(t("Holiday and event forecasting", "节假日与活动预测")):
    render_events(t, dates, temperature)

with st.expander(t("Forecast uncertainty", "预测不确定性")):
    render_uncertainty(t, future, validation, method)

with st.expander(t("Weekly report", "每周报告")):
    render_report(t, future, scores, method, buffer, temperature, source)

with st.expander(t("Management dashboard", "管理仪表盘")):
    render_management(t)

with st.expander(t("Kitchen capacity limits", "厨房产能限制")):
    render_capacity(t, future)

with st.expander(t("Data quality", "数据质量分析")):
    render_quality(t, data)
