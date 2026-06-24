import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="Smart UK University Recommendation System",
    layout="wide"
)

st.title("🎓 Smart UK University Recommendation System")

# =====================================
# LOAD DATA
# =====================================

try:
    df = pd.read_csv("uk_universities.csv")
except Exception as e:
    st.error(f"Error loading CSV: {e}")
    st.stop()

# =====================================
# CLEAN COLUMN NAMES
# =====================================

df.columns = df.columns.str.strip()

# =====================================
# DATA CLEANING
# =====================================

numeric_columns = [
    "UK_rank",
    "World_rank",
    "Student_satisfaction",
    "PG_average_fees_(in_pounds)",
    "Minimum_IELTS_score",
    "International_students",
    "Estimated_cost_of_living_per_year_(in_pounds)"
]

for col in numeric_columns:
    if col in df.columns:

        df[col] = (
            df[col]
            .astype(str)
            .str.replace("%", "", regex=False)
            .str.replace(",", "", regex=False)
            .str.strip()
        )

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

# Remove rows with missing values
df = df.dropna(subset=numeric_columns)

# =====================================
# FEATURE ENGINEERING
# =====================================

df["OverallScore"] = (
    ((150 - df["UK_rank"]) * 0.4)
    +
    ((1000 - df["World_rank"]) * 0.3)
    +
    (df["Student_satisfaction"] * 0.3)
)

df["ValueScore"] = (
    df["Student_satisfaction"]
    /
    df["PG_average_fees_(in_pounds)"].replace(0, 1)
) * 10000

# =====================================
# SIDEBAR FILTERS
# =====================================

st.sidebar.header("🔍 Student Preferences")

ielts = st.sidebar.slider(
    "IELTS Score",
    4.0,
    9.0,
    6.5,
    0.5
)

budget = st.sidebar.number_input(
    "Maximum Tuition Fee (£)",
    min_value=0,
    value=25000
)

living_budget = st.sidebar.number_input(
    "Maximum Living Cost (£)",
    min_value=0,
    value=15000
)

# =====================================
# RECOMMENDATION ENGINE
# =====================================

recommended = df[
    (df["Minimum_IELTS_score"] <= ielts)
    &
    (df["PG_average_fees_(in_pounds)"] <= budget)
    &
    (df["Estimated_cost_of_living_per_year_(in_pounds)"] <= living_budget)
]

recommended = recommended.sort_values("UK_rank")

# =====================================
# RECOMMENDED UNIVERSITIES
# =====================================

st.header("🎯 Recommended Universities")

if len(recommended) > 0:
    st.dataframe(
        recommended[
            [
                "University_name",
                "UK_rank",
                "World_rank",
                "Minimum_IELTS_score",
                "PG_average_fees_(in_pounds)",
                "Student_satisfaction"
            ]
        ]
    )
else:
    st.warning("No universities match your criteria.")

# =====================================
# TOP OVERALL UNIVERSITIES
# =====================================

st.header("🏆 Top Overall Universities")

best_overall = (
    df.sort_values(
        "OverallScore",
        ascending=False
    )
    .head(10)
)

st.dataframe(best_overall)

# =====================================
# BEST VALUE FOR MONEY
# =====================================

st.header("💰 Best Value For Money")

value_uni = (
    df.sort_values(
        "ValueScore",
        ascending=False
    )
    .head(10)
)

st.dataframe(value_uni)

# =====================================
# INTERNATIONAL STUDENTS
# =====================================

st.header("🌍 Best For International Students")

international = (
    df.sort_values(
        "International_students",
        ascending=False
    )
    .head(10)
)

st.dataframe(
    international[
        [
            "University_name",
            "International_students"
        ]
    ]
)

# =====================================
# CHEAPEST UNIVERSITIES
# =====================================

st.header("📉 Lowest Tuition Fee Universities")

cheap = (
    df.sort_values(
        "PG_average_fees_(in_pounds)"
    )
    .head(10)
)

st.dataframe(
    cheap[
        [
            "University_name",
            "PG_average_fees_(in_pounds)"
        ]
    ]
)

# =====================================
# LOWEST LIVING COST
# =====================================

st.header("🏠 Lowest Living Cost Universities")

living = (
    df.sort_values(
        "Estimated_cost_of_living_per_year_(in_pounds)"
    )
    .head(10)
)

st.dataframe(
    living[
        [
            "University_name",
            "Estimated_cost_of_living_per_year_(in_pounds)"
        ]
    ]
)

# =====================================
# COMPARISON
# =====================================

st.header("⚖️ Compare Universities")

if len(df) >= 2:

    col1, col2 = st.columns(2)

    with col1:
        uni1 = st.selectbox(
            "University 1",
            df["University_name"]
        )

    with col2:
        uni2 = st.selectbox(
            "University 2",
            df["University_name"],
            index=1
        )

    comparison = df[
        df["University_name"].isin(
            [uni1, uni2]
        )
    ]

    st.dataframe(comparison)

# =====================================
# CHARTS
# =====================================

st.header("📊 Top 10 UK Universities")

top10 = (
    df.sort_values("UK_rank")
    .head(10)
)

fig, ax = plt.subplots(figsize=(10, 5))
ax.barh(top10["University_name"], top10["UK_rank"])
ax.set_title("Top 10 UK Universities")
st.pyplot(fig)

st.header("😊 Student Satisfaction")

sat = (
    df.sort_values(
        "Student_satisfaction",
        ascending=False
    )
    .head(10)
)

fig, ax = plt.subplots(figsize=(10, 5))
ax.barh(
    sat["University_name"],
    sat["Student_satisfaction"]
)
ax.set_title("Highest Student Satisfaction")
st.pyplot(fig)

st.header("🌎 International Students")

top_int = (
    df.sort_values(
        "International_students",
        ascending=False
    )
    .head(10)
)

fig, ax = plt.subplots(figsize=(10, 5))
ax.barh(
    top_int["University_name"],
    top_int["International_students"]
)
ax.set_title("International Students")
st.pyplot(fig)

# =====================================
# DOWNLOAD
# =====================================

st.header("⬇️ Download Recommendations")

csv = recommended.to_csv(index=False)

st.download_button(
    label="Download CSV",
    data=csv,
    file_name="recommended_universities.csv",
    mime="text/csv"
)

# =====================================
# FOOTER
# =====================================

st.markdown("---")
st.markdown(
    "Developed using Python, Pandas, Streamlit and Data Science"
)