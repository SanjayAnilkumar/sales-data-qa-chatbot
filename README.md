# Sales Data Q&A Chatbot

A Streamlit application that lets a sales manager ask natural-language questions about a CSV. Groq converts the question into a constrained JSON query plan; a deterministic Pandas engine performs every calculation; Groq then explains only the computed result.

## Features
- CSV upload and validation for the seven required fields.
- Revenue calculated locally as `units * unit_price` (INR).
- Sample dashboard with KPIs and revenue breakdowns.
- Groq-powered JSON query planning and short explanations.
- Allowlisted operations, columns, metrics and filters; no AI-generated Python execution.
- Query-plan transparency, result tables and two follow-up questions.
- Unit tests for data validation and the Pandas query engine.

## Dataset
`data/sales_transactions.csv` contains 240 deterministic synthetic sales records. It is generated for this project and contains no real customer or personal data. Required columns: `order_id`, `order_date`, `region`, `product_category`, `units`, `unit_price`, `salesperson`.

## Architecture
1. Streamlit (`app.py`) loads the sample CSV or uploaded CSV.
2. `src/data_processor.py` validates required columns and computes revenue.
3. `src/query_planner.py` sends only the question and column names to Groq and parses a JSON plan.
4. `src/query_engine.py` validates the plan against allowlists and executes it with Pandas.
5. `src/ai_service.py` sends the computed result (not the full CSV) to Groq for a brief explanation and two follow-ups.

The model is `llama-3.3-70b-versatile` (configured in `src/query_planner.py`). Model availability can change; if Groq retires it, update `MODEL` to a currently available Groq model that supports JSON response mode.

## Local setup
Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env  # Windows; on macOS/Linux use: cp .env.example .env
```

Edit `.env` and set `GROQ_API_KEY` to your own key. Never commit `.env`. Run:

```bash
streamlit run app.py
```

The dashboard and sample data load without an API key. Chat questions require a valid Groq key.

## Example questions
- What is the total revenue?
- Which region generated the most revenue?
- Show revenue by product category.
- Which salesperson generated the highest revenue?
- How many units were sold in the South region?
- What was the revenue between 2025-03-01 and 2025-03-31?

## Tests
Run `pytest -q`. The automated tests cover sample data, validation errors, totals, group-by calculations, filters, unsupported plans and empty results. `test-log.md` records the local test status when run in the build environment. Also manually compare at least five answers with independent spreadsheet calculations before submission.

## GitHub
Create an empty GitHub repository, then run from this folder:

```bash
git init
git add .
git commit -m "Build Sales Data Q&A Chatbot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/sales-data-qa-chatbot.git
git push -u origin main
```

Check that `.env` and `.streamlit/secrets.toml` are not in the commit.

## Streamlit Community Cloud
1. Push the project to GitHub.
2. In Streamlit Community Cloud, create an app from the repository and select `main` and `app.py`.
3. In app settings → Secrets, add:

```toml
GROQ_API_KEY = "your_real_key_here"
```

4. Deploy and test the public URL with the sample CSV. Add the live URL here after deployment: **Not deployed yet.**

## Security and limitations
- The API key is read from Streamlit Secrets or `.env`; never hardcode it.
- The full CSV is never sent to Groq. Only the question, column names, and compact calculated result are sent.
- No `eval()` or `exec()` is used. The query engine only permits explicit operations and fields.
- Synthetic sample data is for demonstration only. Do not upload confidential or personally identifiable data.
- This is a teaching/demo app, not an audited financial reporting system. Validate uploaded data and results before business use.
- Free hosting/API tiers may impose resource and rate limits. Uploaded files and chat history are session-based and should not be treated as permanent storage.
