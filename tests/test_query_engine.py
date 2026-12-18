import pandas as pd
import pytest
from src.data_processor import validate_and_prepare
from src.query_engine import execute_query_plan, QueryPlanError

@pytest.fixture
def df():
    return validate_and_prepare(pd.DataFrame({"order_id":["1","2","3"],"order_date":["2025-03-01","2025-03-02","2025-04-01"],"region":["North","South","North"],"product_category":["A","B","A"],"units":[2,3,4],"unit_price":[10,20,10],"salesperson":["Asha","Ravi","Asha"]}))
def test_total_revenue(df):
    p={"operation":"aggregate","metric":"revenue","group_by":[],"filters":[]}; assert execute_query_plan(df,p).value==120
def test_total_units(df):
    p={"operation":"aggregate","metric":"units","group_by":[],"filters":[]}; assert execute_query_plan(df,p).value==9
def test_revenue_by_region(df):
    p={"operation":"group_by","metric":"revenue","group_by":["region"],"filters":[]}; out=execute_query_plan(df,p).table; assert dict(zip(out.region,out.revenue))=={"North":60,"South":60}
def test_date_filter(df):
    p={"operation":"aggregate","metric":"revenue","group_by":[],"filters":[{"column":"order_date","operator":"between","value":["2025-03-01","2025-03-31"]}]}; assert execute_query_plan(df,p).value==80
def test_region_filter(df):
    p={"operation":"aggregate","metric":"units","group_by":[],"filters":[{"column":"region","operator":"equals","value":"North"}]}; assert execute_query_plan(df,p).value==6
def test_empty_result(df):
    p={"operation":"aggregate","metric":"revenue","group_by":[],"filters":[{"column":"region","operator":"equals","value":"West"}]}; assert execute_query_plan(df,p).matched_rows==0
def test_unsupported_metric_rejected(df):
    with pytest.raises(QueryPlanError): execute_query_plan(df,{"operation":"aggregate","metric":"salary","group_by":[],"filters":[]})
def test_unsupported_filter_column_rejected(df):
    with pytest.raises(QueryPlanError): execute_query_plan(df,{"operation":"aggregate","metric":"revenue","group_by":[],"filters":[{"column":"password","operator":"equals","value":"x"}]})
