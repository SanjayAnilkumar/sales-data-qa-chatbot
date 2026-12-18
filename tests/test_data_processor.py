import pandas as pd
import pytest
from src.data_processor import validate_and_prepare, DatasetError

def valid_frame():
    return pd.DataFrame({"order_id":["1","2"],"order_date":["2025-01-01","2025-01-02"],"region":["North","South"],"product_category":["A","B"],"units":[2,3],"unit_price":[10,20],"salesperson":["Asha","Ravi"]})

def test_revenue_is_computed():
    out=validate_and_prepare(valid_frame()); assert out.revenue.tolist()==[20,60]
def test_missing_column_rejected():
    with pytest.raises(DatasetError): validate_and_prepare(valid_frame().drop(columns=["region"]))
def test_empty_rejected():
    with pytest.raises(DatasetError): validate_and_prepare(pd.DataFrame())
def test_invalid_date_rejected():
    f=valid_frame(); f.loc[0,"order_date"]="not-a-date"
    with pytest.raises(DatasetError): validate_and_prepare(f)
def test_duplicate_id_rejected():
    f=valid_frame(); f.loc[1,"order_id"]="1"
    with pytest.raises(DatasetError): validate_and_prepare(f)
def test_invalid_units_rejected():
    f=valid_frame(); f["units"]=f["units"].astype(object); f.loc[0,"units"]="many"
    with pytest.raises(DatasetError): validate_and_prepare(f)
