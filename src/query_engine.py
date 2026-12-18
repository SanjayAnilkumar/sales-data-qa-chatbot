from dataclasses import dataclass
import pandas as pd

ALLOWED_COLUMNS={"order_id","order_date","region","product_category","units","unit_price","salesperson","revenue"}
ALLOWED_METRICS={"revenue","units","orders","average_order_value","average_unit_price"}
ALLOWED_OPERATIONS={"aggregate","group_by","detail"}
ALLOWED_FILTERS={"equals","not_equals","contains","greater_than","less_than","between","on_or_after","on_or_before"}
class QueryPlanError(ValueError): pass
@dataclass
class QueryResult:
    value: object=None
    table: pd.DataFrame=None
    matched_rows: int=0
    metric: str=""

def _validate(plan):
    if not isinstance(plan,dict): raise QueryPlanError("The query plan must be a JSON object.")
    if plan.get("operation") not in ALLOWED_OPERATIONS: raise QueryPlanError("Unsupported operation.")
    if plan.get("metric") not in ALLOWED_METRICS: raise QueryPlanError("Unsupported metric.")
    group=plan.get("group_by",[])
    if not isinstance(group,list) or any(c not in ALLOWED_COLUMNS for c in group): raise QueryPlanError("Unsupported group-by column.")
    if plan["operation"]=="group_by" and not group: raise QueryPlanError("A group_by query needs at least one grouping column.")
    filters=plan.get("filters",[])
    if not isinstance(filters,list): raise QueryPlanError("Filters must be a list.")
    for f in filters:
        if not isinstance(f,dict) or f.get("column") not in ALLOWED_COLUMNS or f.get("operator") not in ALLOWED_FILTERS:
            raise QueryPlanError("A filter contains an unsupported column or operator.")
    if plan.get("limit") is not None and (not isinstance(plan["limit"],int) or not 1<=plan["limit"]<=100):
        raise QueryPlanError("Limit must be an integer from 1 to 100.")

def _metric_series(df, metric):
    if metric=="revenue": return df["revenue"]
    if metric=="units": return df["units"]
    if metric=="orders": return df["order_id"].nunique()
    if metric=="average_order_value":
        return df.groupby("order_id")["revenue"].sum().mean() if not df.empty else 0
    if metric=="average_unit_price": return df["unit_price"]
    raise QueryPlanError("Unsupported metric.")

def execute_query_plan(frame: pd.DataFrame, plan: dict) -> QueryResult:
    _validate(plan)
    df=frame.copy()
    for f in plan.get("filters",[]):
        col,op,val=f["column"],f["operator"],f.get("value")
        if val is None: raise QueryPlanError("Filter value cannot be null.")
        if col=="order_date" and op!="between":
            try: val=pd.to_datetime(val)
            except Exception as exc: raise QueryPlanError("Invalid date filter value.") from exc
        s=df[col]
        try:
            if op=="equals": df=df[s==val]
            elif op=="not_equals": df=df[s!=val]
            elif op=="contains": df=df[s.astype(str).str.contains(str(val),case=False,regex=False)]
            elif op=="greater_than": df=df[s>val]
            elif op=="less_than": df=df[s<val]
            elif op=="on_or_after": df=df[s>=val]
            elif op=="on_or_before": df=df[s<=val]
            elif op=="between":
                if not isinstance(val,list) or len(val)!=2: raise QueryPlanError("between requires a two-item value list.")
                lo,hi=val
                if col=="order_date": lo,hi=pd.to_datetime(lo),pd.to_datetime(hi)
                df=df[s.between(lo,hi)]
        except (TypeError, ValueError) as exc:
            raise QueryPlanError(f"Invalid filter value for {col}.") from exc
    if df.empty:
        return QueryResult(value=None,table=pd.DataFrame(),matched_rows=0,metric=plan["metric"])
    metric=plan["metric"]
    group=plan.get("group_by",[])
    if group:
        if metric=="orders": out=df.groupby(group,dropna=False)["order_id"].nunique().reset_index(name="orders")
        elif metric=="average_order_value":
            per_order=df.groupby(group+ ["order_id"],dropna=False)["revenue"].sum().reset_index()
            out=per_order.groupby(group,dropna=False)["revenue"].mean().reset_index(name=metric)
        elif metric=="average_unit_price": out=df.groupby(group,dropna=False)["unit_price"].mean().reset_index(name=metric)
        else: out=df.groupby(group,dropna=False)[metric].sum().reset_index(name=metric)
        sort=plan.get("sort") or {"column":metric,"direction":"desc"}
        sort_col=sort.get("column",metric) if isinstance(sort,dict) else metric
        direction=sort.get("direction","desc") if isinstance(sort,dict) else "desc"
        if sort_col not in out.columns or direction not in {"asc","desc"}: raise QueryPlanError("Invalid sort configuration.")
        out=out.sort_values(sort_col,ascending=direction=="asc")
        if plan.get("limit"): out=out.head(plan["limit"])
        return QueryResult(table=out.reset_index(drop=True),matched_rows=len(df),metric=metric)
    if metric=="orders": value=int(df["order_id"].nunique())
    elif metric=="average_order_value": value=float(df.groupby("order_id")["revenue"].sum().mean())
    elif metric=="average_unit_price": value=float(df["unit_price"].mean())
    else: value=float(df[metric].sum())
    return QueryResult(value=value,matched_rows=len(df),metric=metric)
