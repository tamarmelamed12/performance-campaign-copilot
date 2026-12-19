import html
import json

import pandas as pd
import streamlit as st

from logic.ai_explanation import generate_ai_explanation
from logic.detection import (
    detect_campaign_anomaly,
    detect_creative_fatigue,
)
from logic.scoring import (
    calculate_campaign_scores,
    calculate_creative_scores,
)


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Performance Campaign Copilot",
    page_icon="◉",
    layout="wide",
)


# =========================================================
# STYLING
# =========================================================

st.html("""
<style>

.stApp {
    background:
        radial-gradient(
            circle at top left,
            rgba(74, 108, 247, 0.08),
            transparent 30%
        ),
        #0b0f14;
}

.block-container {
    max-width: 1180px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}


/* ---------- HEADER ---------- */

.product-eyebrow {
    color: #7f8a99;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 6px;
}

.product-title {
    color: #f5f7fa;
    font-size: 38px;
    line-height: 1.1;
    font-weight: 750;
    letter-spacing: -0.03em;
    margin-bottom: 7px;
}

.product-subtitle {
    color: #8c96a5;
    font-size: 15px;
    margin-bottom: 26px;
}


/* ---------- OVERVIEW ---------- */

.overview-card {
    background: #11171f;
    border: 1px solid #202a36;
    border-radius: 13px;
    padding: 16px 18px;
    min-height: 90px;
}

.overview-label {
    color: #7f8a99;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.overview-value {
    color: #f5f7fa;
    font-size: 25px;
    font-weight: 750;
    margin-top: 4px;
}

.overview-note {
    color: #66717f;
    font-size: 11px;
    margin-top: 1px;
}


/* ---------- RECOMMENDATION CARD ---------- */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #10161d;
    border: 1px solid #202a36 !important;
    border-radius: 15px !important;
}

.rec-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 18px;
}

.rec-badges {
    display: flex;
    gap: 7px;
    margin-bottom: 9px;
}

.badge {
    display: inline-flex;
    align-items: center;
    padding: 4px 8px;
    border-radius: 999px;
    font-size: 10px;
    font-weight: 750;
    letter-spacing: 0.04em;
}

.platform-badge {
    background: #19212b;
    border: 1px solid #273342;
    color: #aab4c0;
}

.urgent {
    background: rgba(248, 81, 73, 0.12);
    border: 1px solid rgba(248, 81, 73, 0.28);
    color: #ff7b72;
}

.high {
    background: rgba(210, 153, 34, 0.12);
    border: 1px solid rgba(210, 153, 34, 0.25);
    color: #e3b341;
}

.medium {
    background: rgba(88, 166, 255, 0.12);
    border: 1px solid rgba(88, 166, 255, 0.25);
    color: #79c0ff;
}

.watch {
    background: rgba(139, 148, 158, 0.12);
    border: 1px solid rgba(139, 148, 158, 0.25);
    color: #a5acb5;
}

.rec-title {
    color: #f4f7fa;
    font-size: 22px;
    font-weight: 750;
    letter-spacing: -0.015em;
    margin-bottom: 2px;
}

.rec-type {
    color: #7f8a99;
    font-size: 12px;
}

.priority-score {
    color: #f5f7fa;
    font-size: 27px;
    font-weight: 750;
    text-align: right;
}

.priority-caption {
    color: #66717f;
    font-size: 9px;
    text-align: right;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

.impact-pill {
    display: inline-block;
    margin-top: 8px;
    color: #c2cad4;
    background: #151d26;
    border: 1px solid #263240;
    padding: 5px 9px;
    border-radius: 8px;
    font-size: 11px;
}


/* ---------- METRICS ---------- */

.metric-row {
    display: flex;
    gap: 8px;
    margin: 14px 0;
}

.mini-metric {
    background: #0d131a;
    border: 1px solid #1c2631;
    border-radius: 8px;
    padding: 7px 10px;
    min-width: 115px;
}

.mini-label {
    color: #66717f;
    font-size: 9px;
    text-transform: uppercase;
    letter-spacing: 0.07em;
}

.mini-value {
    color: #dce3eb;
    font-size: 14px;
    font-weight: 700;
    margin-top: 1px;
}


/* ---------- AI LABEL ---------- */

.ai-label {
    display: inline-block;
    margin-top: 3px;
    margin-bottom: 8px;
    color: #9db1ff;
    background: rgba(74, 108, 247, 0.10);
    border: 1px solid rgba(74, 108, 247, 0.25);
    border-radius: 999px;
    padding: 4px 8px;
    font-size: 9px;
    font-weight: 750;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

.fallback-label {
    display: inline-block;
    margin-top: 3px;
    margin-bottom: 8px;
    color: #a5acb5;
    background: #151d26;
    border: 1px solid #263240;
    border-radius: 999px;
    padding: 4px 8px;
    font-size: 9px;
    font-weight: 750;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}


/* ---------- TEXT ---------- */

.section-label {
    color: #7f8a99;
    font-size: 10px;
    font-weight: 750;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    margin-top: 11px;
    margin-bottom: 2px;
}

.section-text {
    color: #d6dde5;
    font-size: 13px;
    line-height: 1.5;
}

.action-box {
    background: rgba(74, 108, 247, 0.07);
    border: 1px solid rgba(74, 108, 247, 0.22);
    border-radius: 9px;
    padding: 10px 12px;
    margin-top: 13px;
    margin-bottom: 7px;
}

.action-title {
    color: #8ea5ff;
    font-size: 10px;
    font-weight: 750;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 3px;
}

.action-text {
    color: #e4e9ef;
    font-size: 13px;
    line-height: 1.45;
}


/* ---------- TASK LIST ---------- */

.task-title {
    color: #f5f7fa;
    font-size: 22px;
    font-weight: 700;
    margin-top: 20px;
    margin-bottom: 4px;
}

.task-subtitle {
    color: #7f8a99;
    font-size: 13px;
    margin-bottom: 14px;
}

.task-row {
    background: #11171f;
    border: 1px solid #202a36;
    border-radius: 10px;
    padding: 11px 13px;
    margin-bottom: 7px;
}

.task-name {
    color: #e4e9ef;
    font-size: 13px;
    font-weight: 700;
}

.task-meta {
    color: #7f8a99;
    font-size: 11px;
    margin-top: 2px;
}


/* ---------- STREAMLIT ELEMENTS ---------- */

.stButton > button {
    border-radius: 8px;
    font-weight: 700;
    min-height: 36px;
    font-size: 13px;
}

div[role="radiogroup"] {
    gap: 6px;
}

div[role="radiogroup"] label {
    background: #11171f;
    border: 1px solid #202a36;
    padding: 5px 11px;
    border-radius: 999px;
}

</style>
""")


# =========================================================
# HELPERS
# =========================================================

def get_priority_label(score):
    if score >= 80:
        return "Urgent"

    if score >= 60:
        return "High"

    if score >= 40:
        return "Medium"

    return "Watch"


def get_priority_class(score):
    if score >= 80:
        return "urgent"

    if score >= 60:
        return "high"

    if score >= 40:
        return "medium"

    return "watch"


def get_rule_based_explanation(recommendation):
    """
    Safe fallback when the AI API is unavailable.
    All values come directly from the recommendation data.
    """

    if recommendation["type"] == "Campaign Performance Anomaly":

        cpl_change = (
            (
                recommendation["current_cpl"]
                - recommendation["baseline_cpl"]
            )
            / recommendation["baseline_cpl"]
        ) * 100

        what_happened = (
            f'CPL increased by {cpl_change:.1f}% '
            f'from ${recommendation["baseline_cpl"]:.0f} '
            f'to ${recommendation["current_cpl"]:.0f}.'
        )

        why_it_matters = (
            f'At the current performance level, this campaign has '
            f'approximately ${recommendation["excess_spend"]:,.0f} '
            f'in estimated excess spend compared with its baseline.'
        )

        recommended_action = (
            "Review the campaign before scaling further and investigate "
            "which part of the funnel is contributing to the CPL increase."
        )

    else:

        ctr_decline = (
            (
                recommendation["baseline_ctr"]
                - recommendation["current_ctr"]
            )
            / recommendation["baseline_ctr"]
        ) * 100

        cpl_change = (
            (
                recommendation["current_cpl"]
                - recommendation["baseline_cpl"]
            )
            / recommendation["baseline_cpl"]
        ) * 100

        what_happened = (
            f'CTR declined by {ctr_decline:.1f}% while CPL increased '
            f'by {cpl_change:.1f}%. Frequency reached '
            f'{recommendation["frequency"]:.1f}.'
        )

        why_it_matters = (
            f'The combination of declining engagement and rising cost '
            f'indicates possible creative fatigue. Estimated excess '
            f'spend is ${recommendation["excess_spend"]:,.0f}.'
        )

        recommended_action = (
            "Review the creative for replacement or refresh and compare "
            "its performance with the strongest active creative."
        )

    return (
        what_happened,
        why_it_matters,
        recommended_action,
    )


def get_ai_model():
    try:
        return st.secrets.get(
            "OPENROUTER_MODEL",
            "openrouter/free",
        )

    except Exception:
        return "openrouter/free"


def has_ai_key():
    try:
        return bool(
            st.secrets["OPENROUTER_API_KEY"]
        )

    except Exception:
        return False


@st.cache_data(
    show_spinner=False,
    ttl=3600,
)
def get_cached_ai_explanation(
    recommendation_json,
    model,
):
    """
    AI only generates narrative text.
    It does not detect issues or calculate scores.
    """

    recommendation = json.loads(
        recommendation_json
    )

    return generate_ai_explanation(
        recommendation=recommendation,
        api_key=st.secrets[
            "OPENROUTER_API_KEY"
        ],
        model=model,
    )


# =========================================================
# SESSION STATE
# =========================================================

if "tasks" not in st.session_state:
    st.session_state.tasks = []

if "dismissed" not in st.session_state:
    st.session_state.dismissed = []


# =========================================================
# LOAD DEMO DATA
# =========================================================

campaigns = pd.read_csv(
    "data/campaigns.csv"
)

creatives = pd.read_csv(
    "data/creatives.csv"
)

recommendations = []


# =========================================================
# CAMPAIGN DETECTION
# =========================================================

for _, row in campaigns.iterrows():

    if detect_campaign_anomaly(row):

        scores = calculate_campaign_scores(
            row
        )

        recommendations.append({
            "platform": str(
                row["platform"]
            ),
            "name": str(
                row["campaign_name"]
            ),
            "type": (
                "Campaign Performance Anomaly"
            ),
            "priority": scores[
                "priority"
            ],
            "severity": scores[
                "severity"
            ],
            "impact": scores[
                "impact"
            ],
            "confidence": scores[
                "confidence"
            ],
            "excess_spend": scores[
                "excess_spend"
            ],
            "current_cpl": float(
                row["current_cpl"]
            ),
            "baseline_cpl": float(
                row["baseline_cpl"]
            ),
        })


# =========================================================
# CREATIVE DETECTION
# =========================================================

for _, row in creatives.iterrows():

    if detect_creative_fatigue(row):

        scores = calculate_creative_scores(
            row
        )

        recommendations.append({
            "platform": str(
                row["platform"]
            ),
            "name": str(
                row["creative_name"]
            ),
            "type": "Creative Fatigue",
            "priority": scores[
                "priority"
            ],
            "severity": scores[
                "severity"
            ],
            "impact": scores[
                "impact"
            ],
            "confidence": scores[
                "confidence"
            ],
            "excess_spend": scores[
                "excess_spend"
            ],
            "current_ctr": float(
                row["current_ctr"]
            ),
            "baseline_ctr": float(
                row["baseline_ctr"]
            ),
            "current_cpl": float(
                row["current_cpl"]
            ),
            "baseline_cpl": float(
                row["baseline_cpl"]
            ),
            "frequency": float(
                row["frequency"]
            ),
        })


# Highest priority first
recommendations.sort(
    key=lambda item: item["priority"],
    reverse=True,
)


# =========================================================
# ACTIVE RECOMMENDATIONS
# =========================================================

active_recommendations = []

for recommendation in recommendations:

    recommendation_id = (
        f'{recommendation["platform"]}-'
        f'{recommendation["type"]}-'
        f'{recommendation["name"]}'
    )

    if (
        recommendation_id
        not in st.session_state.dismissed
    ):
        active_recommendations.append(
            recommendation
        )


# =========================================================
# HEADER
# =========================================================

st.html("""
<div class="product-eyebrow">
    Morning performance scan
</div>

<div class="product-title">
    Performance Copilot
</div>

<div class="product-subtitle">
    Know what needs your attention before opening Google Ads or Meta.
</div>
""")


# =========================================================
# OVERVIEW
# =========================================================

urgent_count = sum(
    1
    for recommendation
    in active_recommendations
    if recommendation["priority"] >= 80
)

total_excess_spend = sum(
    recommendation["excess_spend"]
    for recommendation
    in active_recommendations
)

approved_count = len(
    st.session_state.tasks
)


overview1, overview2, overview3, overview4 = st.columns(
    4
)


with overview1:
    st.html(f"""
    <div class="overview-card">

        <div class="overview-label">
            Needs attention
        </div>

        <div class="overview-value">
            {len(active_recommendations)}
        </div>

        <div class="overview-note">
            Recommendations found
        </div>

    </div>
    """)


with overview2:
    st.html(f"""
    <div class="overview-card">

        <div class="overview-label">
            Urgent
        </div>

        <div class="overview-value">
            {urgent_count}
        </div>

        <div class="overview-note">
            Review first
        </div>

    </div>
    """)


with overview3:
    st.html(f"""
    <div class="overview-card">

        <div class="overview-label">
            Est. excess spend
        </div>

        <div class="overview-value">
            ${total_excess_spend:,.0f}
        </div>

        <div class="overview-note">
            Across detected issues
        </div>

    </div>
    """)


with overview4:
    st.html(f"""
    <div class="overview-card">

        <div class="overview-label">
            Approved
        </div>

        <div class="overview-value">
            {approved_count}
        </div>

        <div class="overview-note">
            Added to task list
        </div>

    </div>
    """)


st.write("")
st.write("")


# =========================================================
# FILTERS
# =========================================================

filter_choice = st.radio(
    "Filter recommendations",
    [
        "All",
        "Google",
        "Meta",
        "Urgent",
    ],
    horizontal=True,
    label_visibility="collapsed",
)


if filter_choice == "Google":

    filtered_recommendations = [
        recommendation
        for recommendation
        in active_recommendations
        if recommendation["platform"]
        == "Google"
    ]

elif filter_choice == "Meta":

    filtered_recommendations = [
        recommendation
        for recommendation
        in active_recommendations
        if recommendation["platform"]
        == "Meta"
    ]

elif filter_choice == "Urgent":

    filtered_recommendations = [
        recommendation
        for recommendation
        in active_recommendations
        if recommendation["priority"]
        >= 80
    ]

else:

    filtered_recommendations = (
        active_recommendations
    )


st.write("")


# =========================================================
# RECOMMENDATION CARDS
# =========================================================

for recommendation in filtered_recommendations:

    priority_label = get_priority_label(
        recommendation["priority"]
    )

    priority_class = get_priority_class(
        recommendation["priority"]
    )

    recommendation_id = (
        f'{recommendation["platform"]}-'
        f'{recommendation["type"]}-'
        f'{recommendation["name"]}'
    )

    already_approved = any(
        task["id"] == recommendation_id
        for task in st.session_state.tasks
    )


    # ----------------------------
    # FALLBACK TEXT
    # ----------------------------

    (
        fallback_what_happened,
        fallback_why_it_matters,
        fallback_recommended_action,
    ) = get_rule_based_explanation(
        recommendation
    )

    what_happened = (
        fallback_what_happened
    )

    why_it_matters = (
        fallback_why_it_matters
    )

    recommended_action = (
        fallback_recommended_action
    )

    explanation_source = (
        "Rule-based fallback"
    )

    source_class = (
        "fallback-label"
    )


    # ----------------------------
    # AI TEXT
    # ----------------------------

    if has_ai_key():

        try:

            recommendation_json = (
                json.dumps(
                    recommendation,
                    sort_keys=True,
                )
            )

            ai_explanation = (
                get_cached_ai_explanation(
                    recommendation_json,
                    get_ai_model(),
                )
            )

            what_happened = (
                ai_explanation[
                    "what_happened"
                ]
            )

            why_it_matters = (
                ai_explanation[
                    "why_it_matters"
                ]
            )

            recommended_action = (
                ai_explanation[
                    "recommended_action"
                ]
            )

            explanation_source = (
                "AI-generated explanation"
            )

            source_class = (
                "ai-label"
            )

        except Exception:

            explanation_source = (
                "Rule-based fallback"
            )

            source_class = (
                "fallback-label"
            )


    # Prevent AI text from being interpreted as HTML
    safe_what_happened = html.escape(
        str(what_happened)
    )

    safe_why_it_matters = html.escape(
        str(why_it_matters)
    )

    safe_recommended_action = html.escape(
        str(recommended_action)
    )

    safe_name = html.escape(
        str(recommendation["name"])
    )

    safe_platform = html.escape(
        str(recommendation["platform"])
    )

    safe_type = html.escape(
        str(recommendation["type"])
    )


    # ----------------------------
    # CARD
    # ----------------------------

    with st.container(
        border=True
    ):

        st.html(f"""
        <div class="rec-header">

            <div>

                <div class="rec-badges">

                    <span
                        class="badge {priority_class}"
                    >
                        {priority_label.upper()}
                    </span>

                    <span
                        class="badge platform-badge"
                    >
                        {safe_platform}
                    </span>

                </div>

                <div class="rec-title">
                    {safe_name}
                </div>

                <div class="rec-type">
                    {safe_type}
                </div>

                <div class="impact-pill">
                    ${recommendation["excess_spend"]:,.0f}
                    estimated excess spend
                </div>

            </div>

            <div>

                <div class="priority-score">
                    {recommendation["priority"]}
                </div>

                <div class="priority-caption">
                    Priority score
                </div>

            </div>

        </div>


        <div class="metric-row">

            <div class="mini-metric">

                <div class="mini-label">
                    Severity
                </div>

                <div class="mini-value">
                    {recommendation["severity"]}
                </div>

            </div>


            <div class="mini-metric">

                <div class="mini-label">
                    Impact
                </div>

                <div class="mini-value">
                    {recommendation["impact"]}
                </div>

            </div>


            <div class="mini-metric">

                <div class="mini-label">
                    Confidence
                </div>

                <div class="mini-value">
                    {recommendation["confidence"]}%
                </div>

            </div>

        </div>


        <div class="{source_class}">
            {explanation_source}
        </div>


        <div class="section-label">
            What happened
        </div>

        <div class="section-text">
            {safe_what_happened}
        </div>


        <div class="section-label">
            Why it matters
        </div>

        <div class="section-text">
            {safe_why_it_matters}
        </div>


        <div class="action-box">

            <div class="action-title">
                Recommended action
            </div>

            <div class="action-text">
                {safe_recommended_action}
            </div>

        </div>
        """)


        spacer, approve_col, dismiss_col = (
            st.columns(
                [3.3, 1.8, 1],
                vertical_alignment="center",
            )
        )


        # ----------------------------
        # APPROVE
        # ----------------------------

        with approve_col:

            if already_approved:

                st.button(
                    "✓ Added to tasks",
                    key=(
                        f"approved-"
                        f"{recommendation_id}"
                    ),
                    disabled=True,
                    use_container_width=True,
                )

            else:

                if st.button(
                    "Approve & add to tasks",
                    key=(
                        f"approve-"
                        f"{recommendation_id}"
                    ),
                    type="primary",
                    use_container_width=True,
                ):

                    # Extra protection against duplicates
                    if not any(
                        task["id"]
                        == recommendation_id
                        for task
                        in st.session_state.tasks
                    ):

                        st.session_state.tasks.append({
                            "id": (
                                recommendation_id
                            ),
                            "name": (
                                recommendation[
                                    "name"
                                ]
                            ),
                            "platform": (
                                recommendation[
                                    "platform"
                                ]
                            ),
                            "type": (
                                recommendation[
                                    "type"
                                ]
                            ),
                            "priority": (
                                recommendation[
                                    "priority"
                                ]
                            ),
                            "status": "To Do",
                        })

                    st.rerun()


        # ----------------------------
        # DISMISS
        # ----------------------------

        with dismiss_col:

            if st.button(
                "Dismiss",
                key=(
                    f"dismiss-"
                    f"{recommendation_id}"
                ),
                use_container_width=True,
            ):

                if (
                    recommendation_id
                    not in st.session_state.dismissed
                ):

                    st.session_state.dismissed.append(
                        recommendation_id
                    )

                st.rerun()


    st.write("")


# =========================================================
# EMPTY STATE
# =========================================================

if not filtered_recommendations:

    st.info(
        "No recommendations match this filter."
    )


# =========================================================
# TASK LIST
# =========================================================

st.write("")

st.html("""
<div class="task-title">
    Task List
</div>

<div class="task-subtitle">
    Recommendations approved for human review.
</div>
""")


if st.session_state.tasks:

    sorted_tasks = sorted(
        st.session_state.tasks,
        key=lambda task: task["priority"],
        reverse=True,
    )

    for task in sorted_tasks:

        safe_task_name = html.escape(
            str(task["name"])
        )

        safe_task_platform = html.escape(
            str(task["platform"])
        )

        safe_task_type = html.escape(
            str(task["type"])
        )

        safe_task_status = html.escape(
            str(task["status"])
        )

        st.html(f"""
        <div class="task-row">

            <div class="task-name">
                {safe_task_name}
            </div>

            <div class="task-meta">
                {safe_task_platform}
                · {safe_task_type}
                · Priority {task["priority"]}
                · {safe_task_status}
            </div>

        </div>
        """)

else:

    st.caption(
        "No recommendations have been approved yet."
    )