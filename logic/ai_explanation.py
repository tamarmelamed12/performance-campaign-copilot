import json

from openai import OpenAI


def build_verified_facts(recommendation):

    facts = {
        "platform": recommendation["platform"],
        "name": recommendation["name"],
        "issue_type": recommendation["type"],
        "priority": recommendation["priority"],
        "severity": recommendation["severity"],
        "impact": recommendation["impact"],
        "confidence": recommendation["confidence"],
        "estimated_excess_spend": recommendation["excess_spend"],
    }

    if recommendation["type"] == "Campaign Performance Anomaly":

        cpl_change = (
            (
                recommendation["current_cpl"]
                - recommendation["baseline_cpl"]
            )
            / recommendation["baseline_cpl"]
        ) * 100

        facts.update({
            "baseline_cpl": recommendation["baseline_cpl"],
            "current_cpl": recommendation["current_cpl"],
            "cpl_change_percent": round(cpl_change, 1),
        })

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

        facts.update({
            "baseline_ctr": recommendation["baseline_ctr"],
            "current_ctr": recommendation["current_ctr"],
            "ctr_decline_percent": round(ctr_decline, 1),
            "baseline_cpl": recommendation["baseline_cpl"],
            "current_cpl": recommendation["current_cpl"],
            "cpl_change_percent": round(cpl_change, 1),
            "frequency": recommendation["frequency"],
        })

    return facts


def generate_ai_explanation(
    recommendation,
    api_key,
    model="openrouter/free",
):

    client = OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
    )

    facts = build_verified_facts(
        recommendation
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a senior performance marketing analyst. "
                    "You receive verified metrics and scores from a "
                    "deterministic campaign monitoring system. "
                    "Your job is only to explain the existing result "
                    "to a performance marketing manager. "

                    "Never change or recalculate Priority, Severity, "
                    "Impact, or Confidence. "

                    "Use only the facts provided. "
                    "Never invent causes, benchmarks, metrics, "
                    "financial losses, or savings. "

                    "Estimated excess spend must always be described "
                    "as an estimate used for prioritization, never as "
                    "a proven financial loss or guaranteed saving. "

                    "Do not suggest specific root causes unless they "
                    "are present in the provided data. "

                    "Recommended actions must focus on human review "
                    "and investigation. "

                    "Never claim that any action has already been "
                    "executed in Google Ads or Meta. "

                    "Keep each section concise and professional. "

                    "Return valid JSON with exactly these keys: "
                    "what_happened, why_it_matters, recommended_action."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Create the explanation using only "
                    "these verified facts:\n"
                    + json.dumps(
                        facts,
                        indent=2,
                        default=str,
                    )
                ),
            },
        ],
        response_format={
            "type": "json_object"
        },
    )

    content = (
        response
        .choices[0]
        .message
        .content
    )

    parsed = json.loads(content)

    return {
        "what_happened":
            parsed["what_happened"],

        "why_it_matters":
            parsed["why_it_matters"],

        "recommended_action":
            parsed["recommended_action"],
    }