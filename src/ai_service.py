import json
from groq import Groq
from src.query_planner import MODEL
class GroqServiceError(RuntimeError): pass

def explain_result(question, result, api_key):
    if result.matched_rows==0:
        return "No matching records were found in this dataset.",["Show total revenue by region.","Which product category sold the most units?"]
    payload={"question":question,"calculated_value":result.value,"result_table":result.table.to_dict(orient="records") if result.table is not None else None,"matched_rows":result.matched_rows,"metric":result.metric}
    system="Explain only the supplied Pandas result in 1-2 concise sentences. Never change, infer or invent numbers. If a value is absent, say so. Then provide exactly two short relevant follow-up questions. Return JSON with keys explanation and follow_up_questions (array of exactly two strings)."
    try:
        client=Groq(api_key=api_key)
        response=client.chat.completions.create(model=MODEL,temperature=0.2,max_tokens=400,response_format={"type":"json_object"},messages=[{"role":"system","content":system},{"role":"user","content":json.dumps(payload,default=str)}])
        data=json.loads(response.choices[0].message.content)
        explanation=str(data.get("explanation","")).strip()
        followups=data.get("follow_up_questions",[])
        if not explanation or not isinstance(followups,list) or len(followups)!=2:
            raise ValueError("Invalid explanation response")
        return explanation,[str(x) for x in followups]
    except Exception as exc:
        raise GroqServiceError("Groq could not explain the calculated result. The Pandas calculation itself was not changed.") from exc
