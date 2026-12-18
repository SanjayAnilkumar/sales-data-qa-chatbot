import pandas as pd

REQUIRED_COLUMNS = ["order_id", "order_date", "region", "product_category", "units", "unit_price", "salesperson"]
class DatasetError(ValueError):
    """Raised when an uploaded sales dataset is invalid."""

def validate_and_prepare(frame: pd.DataFrame) -> pd.DataFrame:
    if frame is None or frame.empty:
        raise DatasetError("The CSV is empty or contains no data rows.")
    frame = frame.copy()
    frame.columns = [str(c).strip() for c in frame.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
    if missing:
        raise DatasetError("Missing required columns: " + ", ".join(missing))
    frame = frame[REQUIRED_COLUMNS].copy()
    if frame[REQUIRED_COLUMNS].isnull().any().any():
        raise DatasetError("Required columns cannot contain blank values.")
    frame["order_id"] = frame["order_id"].astype(str).str.strip()
    if frame["order_id"].duplicated().any():
        raise DatasetError("order_id values must be unique.")
    dates = pd.to_datetime(frame["order_date"], errors="coerce", format="%Y-%m-%d")
    if dates.isna().any():
        raise DatasetError("order_date must contain valid dates in YYYY-MM-DD format.")
    frame["order_date"] = dates
    for col in ["units", "unit_price"]:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
        if frame[col].isna().any() or (frame[col] < 0).any():
            raise DatasetError(f"{col} must contain non-negative numeric values.")
    if (frame["units"] % 1 != 0).any():
        raise DatasetError("units must contain whole numbers.")
    frame["units"] = frame["units"].astype(int)
    for col in ["region", "product_category", "salesperson"]:
        frame[col] = frame[col].astype(str).str.strip()
        if (frame[col] == "").any():
            raise DatasetError(f"{col} cannot contain blank values.")
    frame["revenue"] = frame["units"] * frame["unit_price"]
    return frame

def load_sales_csv(path) -> pd.DataFrame:
    try:
        return validate_and_prepare(pd.read_csv(path))
    except pd.errors.EmptyDataError as exc:
        raise DatasetError("The CSV file is empty.") from exc
