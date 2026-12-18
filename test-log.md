# Test log

Execution performed in the project build environment.

- Python syntax compilation: **PASS** (`python -m compileall -q app.py src tests`)
- Automated unit tests: **PASS** (`python -m pytest -q` — 14 passed)
- Test warning: one harmless Pandas `FutureWarning` in the invalid-input test fixture; application tests passed.
- Live Groq API integration: **NOT TESTED** (requires the user's own Groq API key and network access).
- Streamlit browser run: **NOT TESTED** in this build environment.
- Streamlit Community Cloud deployment: **NOT DEPLOYED**.

## Automated coverage

| Test | Result |
|---|---|
| Revenue is computed as units × unit_price | PASS |
| Missing required column rejected | PASS |
| Empty dataset rejected | PASS |
| Invalid date rejected | PASS |
| Duplicate order ID rejected | PASS |
| Invalid units rejected | PASS |
| Total revenue | PASS |
| Total units | PASS |
| Revenue grouped by region | PASS |
| Date-range filter | PASS |
| Region filter | PASS |
| Empty result | PASS |
| Unsupported metric rejected | PASS |
| Unsupported filter column rejected | PASS |

## Remaining assignment checks

- Manually cross-check at least five answers in a spreadsheet before final submission.
- Run at least ten natural-language prompts against the live Groq integration and record the actual results.
- Make one documented planner-prompt improvement, rerun the same prompt set, and honestly report whether it helped.
