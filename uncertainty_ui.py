import pandas as pd
import streamlit as st

from uncertainty import error_band


def render_uncertainty(t, future, validation, method):
    level = st.slider(t("Target historical coverage (%)", "目标历史覆盖率（%）"), 50, 95, 80, 5)
    low, high, radius = error_band(future["predicted_demand"], validation["demand"],
                                  validation[method], level / 100)
    band = pd.DataFrame({"date": future["date"], "lower": low, "forecast": future["predicted_demand"],
                         "upper": high})
    st.line_chart(band.set_index("date"))
    st.dataframe(band, hide_index=True)
    st.caption(t(f"Band width uses the {level}th percentile of absolute holdout errors ({radius:.1f} portions). "
                 "Future coverage can differ.",
                 f"范围使用留出误差绝对值的第 {level} 百分位数（{radius:.1f} 份），未来覆盖率可能变化。"))
