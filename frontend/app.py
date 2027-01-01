import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import json
from dotenv import load_dotenv

load_dotenv()

import pandas as pd
import streamlit as st


API_URL = os.getenv("STRESS_API_URL", "http://127.0.0.1:8000/predict")
API_ROOT_URL = API_URL.rsplit("/", 1)[0]
EXPLAIN_URL = os.getenv("STRESS_EXPLAIN_URL", f"{API_ROOT_URL}/explain")


def post_json(url, payload):
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=15) as response:
        result = json.loads(response.read().decode("utf-8"))
    if not isinstance(result, dict):
        raise ValueError("The API response must be a JSON object.")
    return result

st.set_page_config(
    page_title="StressGuard",
    page_icon=":material/psychology:",
    layout="wide",
)

st.markdown(
    """
    <style>
    :root {
        --sg-primary: #0f766e;
        --sg-primary-dark: #115e59;
        --sg-background: #f3f7f6;
        --sg-surface: #ffffff;
        --sg-text: #18312f;
        --sg-muted: #607571;
        --sg-border: #dbe7e4;
    }
    .stApp { background: var(--sg-background); color: var(--sg-text); }
    [data-testid="stHeader"] { background: transparent; }
    .hero {
        background: linear-gradient(135deg, #164e63 0%, #0f766e 100%);
        color: white;
        padding: 2rem;
        border-radius: 18px;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 30px rgba(15, 118, 110, 0.16);
    }
    .hero h1 { color: white; margin-bottom: 0.25rem; }
    .hero p { color: #d8f3ef; margin: 0; }
    h1, h2, h3, [data-testid="stMarkdownContainer"] p,
    [data-testid="stWidgetLabel"] p {
        color: var(--sg-text);
    }
    [data-testid="stMetric"] {
        background: var(--sg-surface);
        border: 1px solid var(--sg-border);
        border-radius: 14px;
        padding: 1rem;
    }
    [data-testid="stForm"] {
        background: var(--sg-surface);
        border: 1px solid var(--sg-border);
        border-radius: 18px;
        padding: 1.25rem;
        box-shadow: 0 8px 24px rgba(24, 49, 47, 0.06);
    }
    [data-testid="stForm"] [data-testid="stMarkdownContainer"] h3,
    [data-testid="stForm"] [data-testid="stMarkdownContainer"] h2 {
        color: var(--sg-primary-dark);
        border-bottom: 1px solid var(--sg-border);
        padding-bottom: 0.5rem;
    }
    .stButton > button,
    [data-testid="stFormSubmitButton"] > button {
        background: var(--sg-primary);
        color: white;
        border: 1px solid var(--sg-primary);
        border-radius: 10px;
        font-weight: 700;
    }
    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        background: var(--sg-primary-dark);
        border-color: var(--sg-primary-dark);
        color: white;
    }
    [data-testid="stAlert"] {
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>StressGuard</h1>
        <p>Predict your stress level from lifestyle and wellbeing information.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("stress_form"):
    st.subheader("Personal details")
    c1, c2, c3 = st.columns(3)
    with c1:
        age = st.number_input("Age", min_value=13, max_value=100, value=22, step=1)
        occupation = st.text_input("Occupation", "Student")
    with c2:
        substance_taken = st.selectbox(
            "Substance taken",
            ["NoSubstance", "None", "Caffeine", "Alcohol", "Other"],
        )

    st.subheader("Sleep")
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        sleep_hours = st.number_input("Sleep hours", 0.0, 24.0, 7.0, 0.1)
        sleep_quality = st.slider("Sleep quality", 1, 5, 3)
    with s2:
        bedtime_hour_numeric = st.number_input(
            "Bedtime (24-hour)", 0.0, 24.0, 23.0, 0.1
        )
        wakeup_hour_numeric = st.number_input(
            "Wake-up (24-hour)", 0.0, 24.0, 7.0, 0.1
        )
    with s3:
        sleep_latency_min = st.number_input(
            "Sleep latency (minutes)", 0.0, 300.0, 20.0, 1.0
        )
        night_wakeups = st.number_input("Night wake-ups", 0, 20, 1)
    with s4:
        sleep_debt_hours = st.number_input(
            "Sleep debt (hours)", 0.0, 24.0, 0.5, 0.1
        )

    st.subheader("Lifestyle")
    l1, l2, l3, l4 = st.columns(4)
    with l1:
        working_hours = st.number_input("Working hours", 0.0, 24.0, 8.0, 0.1)
        exercise_time_min = st.number_input(
            "Exercise minutes", 0.0, 300.0, 30.0, 5.0
        )
    with l2:
        screen_time_hours = st.number_input("Screen time", 0.0, 24.0, 6.0, 0.1)
        social_media_hours = st.number_input(
            "Social media hours", 0.0, 24.0, 2.0, 0.1
        )
    with l3:
        meals_skipped = st.number_input("Meals skipped", 0, 10, 0)
    with l4:
        diet_quality = st.selectbox("Diet quality", ["Poor", "Average", "Good"])

    st.subheader("Wellbeing")
    w1, w2, w3, w4 = st.columns(4)
    with w1:
        mood = st.slider("Mood", 1, 10, 5)
        anxiety = st.slider("Anxiety", 1, 10, 5)
        emotion = st.selectbox(
            "Emotion",
            ["Happy", "Calm", "Neutral", "Worried", "Anxious", "Stressed", "Exhausted"],
        )
    with w2:
        energy = st.slider("Energy", 1, 10, 5)
        concentration = st.slider("Concentration", 1, 10, 5)
        irritability = st.slider("Irritability", 1, 10, 5)
    with w3:
        feeling_overwhelmed = st.slider("Feeling overwhelmed", 1, 10, 5)
        physical_symptom = st.selectbox(
            "Physical symptom",
            ["NoSymptom", "None", "Headache", "Fatigue", "Pain", "Other"],
        )
    with w4:
        loneliness = st.slider("Loneliness", 1, 10, 3)
        social_interaction_hours = st.number_input(
            "Social interaction hours", 0.0, 24.0, 3.0, 0.1
        )

    st.subheader("Workload")
    q1, q2, q3 = st.columns(3)
    with q1:
        deadlines_this_week = st.number_input(
            "Deadlines this week", 0, 30, 3
        )
    with q2:
        workload_vs_capacity = st.slider("Workload vs capacity", 1, 10, 5)
    with q3:
        workload_ratio = st.number_input(
            "Workload ratio", 0.0, 5.0, 1.0, 0.1
        )

    submitted = st.form_submit_button(
        "Predict stress level",
        width="stretch",
        type="primary",
    )

if submitted:
    payload = {
        "age": int(age),
        "occupation": occupation,
        "sleep_hours": float(sleep_hours),
        "sleep_quality": float(sleep_quality),
        "working_hours": float(working_hours),
        "exercise_time_min": float(exercise_time_min),
        "screen_time_hours": float(screen_time_hours),
        "social_media_hours": float(social_media_hours),
        "meals_skipped": int(meals_skipped),
        "diet_quality": diet_quality,
        "substance_taken": substance_taken,
        "mood": int(mood),
        "anxiety": int(anxiety),
        "emotion": emotion,
        "physical_symptom": physical_symptom,
        "bedtime_hour_numeric": float(bedtime_hour_numeric),
        "sleep_latency_min": float(sleep_latency_min),
        "night_wakeups": int(night_wakeups),
        "energy": int(energy),
        "concentration": int(concentration),
        "irritability": int(irritability),
        "feeling_overwhelmed": int(feeling_overwhelmed),
        "deadlines_this_week": int(deadlines_this_week),
        "workload_vs_capacity": int(workload_vs_capacity),
        "social_interaction_hours": float(social_interaction_hours),
        "loneliness": int(loneliness),
        "sleep_debt_hours": float(sleep_debt_hours),
        "workload_ratio": float(workload_ratio),
    }

    try:
        result = post_json(API_URL, payload)
        level = str(result["stress_level"])
        stress_score = float(result["stress_score"])
        color = {
            "Low": "#15803d",
            "Medium": "#b45309",
            "High": "#b91c1c",
        }.get(level, "#164e63")
        st.success(f"Predicted stress level: **{level}**")
        st.markdown(
            f'<div style="text-align:center;font-size:2rem;color:{color};'
            f'font-weight:700;padding:1rem;">{level}</div>',
            unsafe_allow_html=True,
        )
        st.metric("Predicted stress score", f"{stress_score:.1f} / 100")
    except HTTPError as exc:
        st.error(f"The prediction API returned HTTP {exc.code}: {exc.reason}")
    except URLError:
        st.error(
            "Cannot reach the prediction API. Start it with "
            "`uvicorn main:app --reload` from the backend directory."
        )
    except (KeyError, json.JSONDecodeError, TimeoutError, TypeError, ValueError) as exc:
        st.error(f"The prediction API response was invalid: {exc}")
    else:
        try:
            explanation = post_json(EXPLAIN_URL, payload)
            contributions = pd.DataFrame(explanation["contributions"])
            required_columns = {"feature", "shap_value", "impact"}
            if not required_columns.issubset(contributions.columns):
                raise ValueError(
                    "The explanation response is missing feature contribution data."
                )
            if contributions.empty:
                raise ValueError("The explanation response contains no contributions.")

            top_contributions = contributions.head(10)
            chart_data = (
                top_contributions[["feature", "shap_value"]]
                .sort_values("shap_value")
                .reset_index(drop=True)
            )
            with st.container(border=True):
                st.subheader("Why this prediction?")
                st.caption(
                    "Positive SHAP values support the predicted category; "
                    "negative values push away from it."
                )
                st.echarts_chart(
                    {
                        "dataset": {"source": chart_data},
                        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
                        "grid": {"left": "24%", "right": "8%", "top": "4%", "bottom": "8%"},
                        "xAxis": {"type": "value", "name": "SHAP value"},
                        "yAxis": {"type": "category", "inverse": True},
                        "series": [
                            {
                                "type": "bar",
                                "encode": {"x": "shap_value", "y": "feature"},
                                "itemStyle": {"color": "#0f766e"},
                            }
                        ],
                    },
                    height=360,
                    alt=f"Top feature contributions for the predicted {level} stress category",
                )
                st.dataframe(
                    top_contributions,
                    hide_index=True,
                    alt="Top stress prediction features with signed SHAP values and impacts",
                )
        except HTTPError as exc:
            st.warning(
                f"The prediction succeeded, but the explanation API returned "
                f"HTTP {exc.code}: {exc.reason}",
                title="Explanation unavailable",
            )
        except URLError:
            st.warning(
                "The prediction succeeded, but the explanation API could not be reached.",
                title="Explanation unavailable",
            )
        except (
            KeyError,
            json.JSONDecodeError,
            TimeoutError,
            TypeError,
            ValueError,
        ) as exc:
            st.warning(
                f"The prediction succeeded, but the explanation response was invalid: {exc}",
                title="Explanation unavailable",
            )
