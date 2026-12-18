import json
from groq import Groq
from src.query_engine import ALLOWED_COLUMNS, ALLOWED_METRICS, ALLOWED_OPERATIONS, ALLOWED_FILTERS
class PlannerError(RuntimeError): pass
MODEL="openai/gpt-oss-120b"
SYSTEM_PROMPT="""You translate a sales manager's question into one JSON query plan. Return JSON only, no markdown. Never calculate or invent results. Allowed operations: aggregate, group_by, detail. Allowed metrics: revenue, units, orders, average_order_value, average_unit_price. Allowed columns: order_id, order_date, region, product_category, units, unit_price, salesperson, revenue. Allowed filter operators: equals, not_equals, contains, greater_than, less_than, between, on_or_after, on_or_before. Schema: {"operation":"aggregate|group_by|detail","metric":"revenue|units|orders|average_order_value|average_unit_price","group_by":[],"filters":[],"sort":{"column":"revenue","direction":"desc"},"limit":10}. Each filter has column, operator, value. For group ranking use operation group_by and group_by columns. Use exact values matching the dataset. Dates must be YYYY-MM-DD. If the question cannot be represented with available columns, return {"unsupported":true}."""
def create_query_plan(question, columns, api_key):
    try:
        client=Groq(api_key=api_key)
        response=client.chat.completions.create(model=MODEL,temperature=0.0,max_tokens=700,response_format={"type":"json_object"},messages=[{"role":"system","content":SYSTEM_PROMPT},{"role":"user","content":json.dumps({"question":question,"available_columns":columns},ensure_ascii=False)}])
        plan=json.loads(response.choices[0].message.content)
    except Exception as exc:
        raise PlannerError("Groq could not create a valid query plan. Check the API key, model availability and network connection.") from exc
    if plan.get("unsupported") is True:
        raise PlannerError("This data does not contain that information.")
    if plan.get("operation") not in ALLOWED_OPERATIONS or plan.get("metric") not in ALLOWED_METRICS:
        raise PlannerError("The AI returned an unsupported query plan.")
    return plan
