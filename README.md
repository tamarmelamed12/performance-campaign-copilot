# Performance Campaign Copilot

Performance Campaign Copilot is a read-only MVP that helps performance marketers decide what to investigate first across Google Ads and Meta Ads.

## Live Demo

https://tamar-performance-copilot.streamlit.app/

The system uses deterministic rules to detect performance issues and calculate Severity, Impact, Confidence, and Priority.

After an issue has already been detected and scored, an LLM accessed via OpenRouter generates a concise explanation and recommended action for the campaign manager.

The AI cannot change detection results, component scores, or Priority.

The MVP does not connect to advertising platforms and does not execute real campaign changes.

---

## Core MVP Capabilities

The MVP includes two core analytical capabilities:

1. Campaign Performance Anomaly Detection
2. Meta Creative Fatigue Detection

Cross-platform prioritization is used to rank detected issues across Google Ads and Meta Ads.

---

## Architecture

```text
Demo CSV data
      ↓
Rule-based detection
      ↓
Severity / Impact / Confidence
      ↓
Priority Score
      ↓
Cross-platform ranking
      ↓
LLM explanation layer
      ↓
Human review
      ↓
Approve to Task List or Dismiss
```

Detection and scoring are deterministic.

The AI is used only as a communication layer after the recommendation has already been detected and scored.

---

# Campaign Performance Anomaly Detection

A campaign is flagged only when all three conditions are true:

```text
CPL increase >= 25%
```

```text
Current Spend >= 1.5 × Target CPL
```

```text
Current Conversions >= 3
```

CPL increase is calculated as:

```text
CPL Increase =
(Current CPL - Baseline CPL)
÷ Baseline CPL
```

Example:

```text
Baseline CPL = $100
Current CPL = $150

CPL Increase = 50%
```

---

# Creative Fatigue Detection

A Meta creative must first satisfy:

```text
Impressions >= 5,000
```

and:

```text
Frequency >= 3
```

It is then flagged when at least one of the following conditions is true:

```text
CTR decline >= 20%
```

or:

```text
CPL increase >= 20%
```

CTR decline is calculated as:

```text
CTR Decline =
(Baseline CTR - Current CTR)
÷ Baseline CTR
```

CPL increase is calculated as:

```text
CPL Increase =
(Current CPL - Baseline CPL)
÷ Baseline CPL
```

---

# Severity

## Campaign Severity

Campaign Severity represents the size of the CPL increase.

```text
Severity =
(CPL Increase ÷ 75%) × 100
```

The score is capped between 0 and 100.

A CPL increase of 75% therefore reaches the maximum Severity score of 100.

---

## Creative Severity

Creative Severity combines three signals:

```text
Severity =
0.40 × CTR Score
+ 0.40 × CPL Score
+ 0.20 × Frequency Score
```

Where:

```text
CTR Score =
(CTR Decline ÷ 40%) × 100
```

```text
CPL Score =
(CPL Increase ÷ 50%) × 100
```

```text
Frequency Score =
((Frequency - 3) ÷ 3) × 100
```

Each component is capped between 0 and 100.

---

# Impact

Impact estimates the amount of spend above the baseline performance level.

Expected Spend is calculated as:

```text
Expected Spend =
Current Conversions × Baseline CPL
```

Excess Spend is:

```text
Excess Spend =
max(
    0,
    Current Spend - Expected Spend
)
```

Impact is calculated as:

```text
Impact =
Excess Spend
÷ (10 × Target CPL)
× 100
```

The result is capped between 0 and 100.

Estimated excess spend is used as a prioritization signal.

It should not be interpreted as a verified financial loss or guaranteed saving.

---

# Confidence

Confidence is a deterministic data-volume score.

It is not statistical probability and it is not AI confidence.

## Campaign Confidence

```text
Spend Score =
Current Spend
÷ (10 × Target CPL)
× 100
```

```text
Conversion Score =
Current Conversions
÷ 10
× 100
```

Then:

```text
Confidence =
0.50 × Spend Score
+ 0.50 × Conversion Score
```

Each component is capped between 0 and 100.

---

## Creative Confidence

```text
Impression Score =
Impressions
÷ 15,000
× 100
```

```text
Frequency Confidence =
Frequency
÷ 4
× 100
```

Then:

```text
Confidence =
0.50 × Impression Score
+ 0.50 × Frequency Confidence
```

Each component is capped between 0 and 100.

---

# Priority Score

Every detected recommendation receives a final Priority Score:

```text
Priority =
0.45 × Impact
+ 0.35 × Severity
+ 0.20 × Confidence
```

Priority levels:

```text
80–100  = Urgent
60–79.9 = High
40–59.9 = Medium
Below 40 = Watch
```

Recommendations are sorted from highest to lowest Priority.

Severity, Impact, and Confidence are displayed next to every recommendation so the campaign manager can understand why one issue ranks above another.

---

# AI Explanation Layer

The project includes an LLM-based explanation layer accessed through OpenRouter.

The AI runs only after detection and scoring have already been completed.

The model receives verified recommendation data such as:

- Platform
- Recommendation type
- Current performance metrics
- Baseline performance metrics
- Frequency when relevant
- Estimated excess spend
- Severity
- Impact
- Confidence
- Priority

The AI generates three fields:

```text
What happened
Why it matters
Recommended action
```

The AI is explicitly instructed not to:

- Change Priority
- Change Severity
- Change Impact
- Change Confidence
- Recalculate the scores
- Invent metrics
- Invent benchmarks
- Claim an unverified cause as fact
- Describe estimated excess spend as a proven financial loss
- Execute advertising-platform actions

The AI therefore explains the deterministic recommendation rather than making the decision itself.

If the AI service is unavailable, the application falls back to deterministic rule-based explanation templates so the MVP remains usable.

---

# Human Review

Every recommendation is advisory.

A performance marketing manager remains responsible for investigating the issue and deciding whether action should be taken.

The system does not automatically modify campaigns.

The AI cannot change budgets, bids, targeting, creatives, campaign status, or advertising-platform settings.

---

# Approve

When the user selects:

```text
Approve & add to tasks
```

the recommendation is added to the Task List.

The same recommendation cannot be approved twice during the same Streamlit session.

Approve does not make any real change in Google Ads or Meta Ads.

---

# Dismiss

When the user selects:

```text
Dismiss
```

the recommendation is removed from the active recommendation view.

It is not added to the Task List.

Dismissed recommendations are stored only during the current Streamlit session.

---

# Demo Validation Cases

The demo dataset intentionally contains positive, negative, and borderline cases.

## Detected Campaign Anomalies

```text
Enterprise Search
Enterprise Leads
```

## Detected Creative Fatigue Cases

```text
Video A
Video C
```

## Non-Triggering Cases

Examples include:

```text
Brand Search
Lead Gen US
Video B
Static A
```

These cases do not meet the required detection thresholds.

---

## Borderline Case

The dataset also includes:

```text
Borderline Search
```

Its values are:

```text
Baseline CPL = $100
Current CPL = $124
```

This represents a 24% CPL increase.

The campaign anomaly threshold is 25%.

Therefore, Borderline Search is correctly not flagged.

This demonstrates that the detector distinguishes between a true threshold breach and a case that is close to, but still below, the threshold.

---

# Current MVP Data

The current MVP uses demo CSV data for Google and Meta campaign examples.

This keeps detection and scoring reproducible during the course project.

The AI does not receive raw advertising-platform access.

It only receives the verified recommendation data created by the deterministic system.

---

# Current Limitations

The MVP does not currently connect to:

- Live Google Ads data
- Live Meta Ads data
- CRM data

The system does not:

- Change budgets
- Pause campaigns
- Modify bids
- Change targeting
- Replace creatives
- Execute advertising-platform actions

Task and dismissal state is currently stored only during the active Streamlit session.

Estimated excess spend may overlap between campaign-level and creative-level issues and should not be interpreted as verified savings.

---

# Local Setup

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

Run the detection test:

```bash
python test_detection.py
```

Run the Streamlit application:

```bash
streamlit run app.py
```

---

# AI Configuration

The project uses OpenRouter for the LLM explanation layer.

The local `.streamlit/secrets.toml` file contains:

```toml
OPENROUTER_API_KEY = "your-key"
OPENROUTER_MODEL = "openrouter/free"
```

The real API key is excluded from Git and must never be committed to the repository.

For the deployed Streamlit Community Cloud version, the same values are stored in the application's Streamlit Secrets settings rather than in GitHub.

---

# Deployment

The project is deployed using Streamlit Community Cloud.

Live application:

https://tamar-performance-copilot.streamlit.app/

The deployed application is intended to be publicly accessible for project review.