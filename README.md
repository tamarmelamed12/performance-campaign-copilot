# Performance Campaign Copilot

A read-only Streamlit MVP that ranks potential Google and Meta campaign issues and Meta creative fatigue using demo CSV data. It does not connect to advertising platforms or make changes to them. Detection, scores, and explanations are rule-based; AI is not used.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Run the demo detection script with `python test_detection.py` and the automated checks with `python -m unittest discover -s tests -v`. Run commands from the project root.

## Detection

A campaign is flagged when **all** of these are true:

- `(current CPL - baseline CPL) / baseline CPL >= 0.25`
- Current spend >= 1.5 × target CPL
- Current conversions >= 3

A creative is flagged when impressions >= 5,000 and frequency >= 3, and **at least one** of the following is true:

- CTR decline `(baseline CTR - current CTR) / baseline CTR >= 0.20`
- CPL increase `(current CPL - baseline CPL) / baseline CPL >= 0.20`

The calculations assume positive baseline CPL, baseline CTR, and target CPL. The demo data is trusted and uses consistent periods for current metrics; the app does not validate arbitrary input data.

## Scoring

All component scores below are clamped to the range 0–100. Percentages in the formulas are represented as fractions (for example, 25% = 0.25).

**Campaign severity** = clamp `(CPL increase / 0.75) × 100`.

**Creative severity** = 0.40 × CTR score + 0.40 × CPL score + 0.20 × frequency score, where:

- CTR score = clamp `(CTR decline / 0.40) × 100`
- CPL score = clamp `(CPL increase / 0.50) × 100`
- Frequency score = clamp `((frequency - 3) / 3) × 100`

For both types, expected spend = current conversions × baseline CPL; excess spend = max(0, current spend − expected spend); and **impact** = clamp `(excess spend / (10 × target CPL)) × 100`. This is a baseline comparison, not verified savings.

**Campaign confidence** = 0.5 × clamp `(current spend / (10 × target CPL)) × 100` + 0.5 × clamp `(current conversions / 10) × 100`.

**Creative confidence** = 0.5 × clamp `(impressions / 15,000) × 100` + 0.5 × clamp `(frequency / 4) × 100`.

Confidence is a deterministic data-volume score, not a statistical probability or AI confidence. Priority = 0.45 × impact + 0.35 × severity + 0.20 × confidence, rounded to one decimal. The score is calculated before component scores are rounded for display, so recalculating from displayed values can differ slightly. Recommendations are sorted by descending priority: Urgent >= 80, High >= 60, Medium >= 40, otherwise Watch.

## Review actions

Approve adds a recommendation once to the visible Task list and disables its approval button. The approved recommendation remains visible until dismissed. Dismiss hides the recommendation from active results and overview counts; it does not create a task. If an already approved recommendation is dismissed, its existing task remains. The task list and dismissals are stored only in the current Streamlit session and reset when that session ends. No external action is performed.

The overview sums excess spend across active recommendations. A campaign and one of its creatives can overlap, so that total can double-count spend. Filters affect the recommendation list, not the overview.

## Demo cases

Enterprise Search and Enterprise Leads are campaign anomalies; Video A and Video C are creative fatigue examples. Brand Search, Lead Gen US, Video B, and Static A do not trigger. Borderline Search has a baseline CPL of $100 and current CPL of $124: its 24% increase is below the 25% campaign threshold, so it is not flagged.

## Limitations

CSV files are demo data; no live advertising APIs or CRM are connected. There are no campaign edits, budget changes, pauses, or creative replacements. Tasks and dismissals are not persistent, and recommendations require human review.
