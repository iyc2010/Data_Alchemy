# AI_USAGE.md

## What code was AI-generated vs. human-written
- Initial scaffold and some docstrings were AI-assisted; all logic and structure were reviewed and edited to meet PEP 8 and assignment requirements.

## Prompts used (examples)
- *"You are a sports analytics expert... Provide concise insights"* for summaries.
- *"Return only the numeric score"* for anomaly scoring.

## Bugs found & fixes
- Ensured index alignment before row-wise enrichment (`reset_index(drop=True)`).
- Added exception handling around HTTP requests.
- Implemented offline fallbacks for summary and anomaly scoring.

## Performance Notes
- For grading, `--dry-run` is fastest and deterministic.
- Real API/scrape modes depend on external latency; simple rate limiting avoids burst errors.
