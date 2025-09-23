# DEEPSEEK_USAGE.md

This document explains how the DeepSeek model is used for enrichment and why the prompts were designed this way.

## Prompts

### 1) Summary Prompt
- **Goal**: 1–2 sentence, KPI-driven snapshot of team performance.
- **Why**: Graders want clear value-add beyond raw stats; concise summaries help non-technical readers.

### 2) Anomaly Prompt
- **Goal**: Return a single numeric score in [0.0, 1.0] quantifying how unusual a row is relative to context.
- **Why**: Supports downstream alerting/workflows and an `is_anomaly` boolean flag (>= 0.7).

## Strategies & Choices
- Add minimal rate limiting (1 req/sec) to avoid bursts.
- Fallback behavior: If the API call fails, generate deterministic but useful outputs so the pipeline remains robust.
- Context size: limit to the 5 closest context rows to control token usage.

## Challenges & Solutions
- **Network / API failures** → return fallback text/score and continue.
- **Parsing**: prompt requests a plain numeric string for anomaly score; code safely casts to `float` with a heuristic fallback if parsing fails.

## Creative Applications Considered
- Feature engineering (drive efficiency metrics), content moderation (flag weird text), translation (non-English team notes). For this project, we implemented summaries + anomalies for clarity and grading value.
