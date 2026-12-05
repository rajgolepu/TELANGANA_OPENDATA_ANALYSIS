"""Reproducible loading and aggregation for Telangana public weather data."""
import re
import pandas as pd

METRICS = ["rain_mm", "temp_min", "temp_max", "humidity_min", "humidity_max", "wind_min", "wind_max"]

def _key(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())

ALIASES = {
    "district": ["District"], "mandal": ["Mandal"], "date": ["Date"],
    "rain_mm": ["Rain (mm)", "Rainfall (mm)", "rain_mm"],
    "temp_min": ["Min Temp (°C)", "temp_min (⁰C)", "Minimum Temperature", "temp_min"],
    "temp_max": ["Max Temp (°C)", "temp_max (⁰C)", "Maximum Temperature", "temp_max"],
    "humidity_min": ["Min Humidity (%)", "humidity_min (%)", "humidity_min"],
    "humidity_max": ["Max Humidity (%)", "humidity_max (%)", "humidity_max"],
    "wind_min": ["Min Wind Speed (Kmph)", "wind_speed_min (Kmph)", "wind_min"],
    "wind_max": ["Max Wind Speed (Kmph)", "wind_speed_max (Kmph)", "wind_max"],
}

def load_weather(path):
    raw = pd.read_csv(path, low_memory=False)
    by_key = {_key(c): c for c in raw.columns}
    rename = {}
    for target, aliases in ALIASES.items():
        for alias in aliases:
            if _key(alias) in by_key:
                rename[by_key[_key(alias)]] = target
                break
        else:
            raise ValueError(f"Missing expected column {target}; available: {list(raw.columns)}")
    df = raw.rename(columns=rename)[list(ALIASES)].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce", format="mixed", dayfirst=True).dt.normalize()
    for col in ["district", "mandal"]:
        df[col] = df[col].astype("string").str.strip().str.upper().replace("", pd.NA)
    for col in METRICS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    invalid_rows = df[["date", "district", "mandal"]].isna().any(axis=1)
    df = df.loc[~invalid_rows].copy()
    duplicates = int(df.duplicated().sum())
    df = df.drop_duplicates()
    invalid = {}
    for c in ["rain_mm", "wind_min", "wind_max"]:
        bad = df[c].lt(0)
        invalid[c] = int(bad.sum())
        df.loc[bad, c] = float("nan")
    for c in ["humidity_min", "humidity_max"]:
        bad = df[c].lt(0) | df[c].gt(100)
        invalid[c] = int(bad.sum())
        df.loc[bad, c] = float("nan")
    for lo, hi in [("temp_min", "temp_max"), ("humidity_min", "humidity_max"), ("wind_min", "wind_max")]:
        bad = df[lo].gt(df[hi])
        invalid[f"{lo}>{hi}"] = int(bad.sum())
        df.loc[bad, [lo, hi]] = float("nan")
    # Multiple records per mandal/date may represent distinct stations; retain
    # distinct observations and average within mandal/day before district aggregation.
    counts = {"raw_rows": len(raw), "invalid_key_rows": int(invalid_rows.sum()),
              "exact_duplicates_removed": duplicates, "clean_rows": len(df),
              "first_date": df.date.min(), "last_date": df.date.max(),
              "districts": df.district.nunique(), "district_mandal_pairs": df[["district","mandal"]].drop_duplicates().shape[0]}
    quality = pd.Series({**counts, **{f"invalid_{k}": v for k,v in invalid.items()},
                         **{f"missing_{k}": int(df[k].isna().sum()) for k in METRICS}}, name="value")
    return df.sort_values("date").reset_index(drop=True), quality

def daily_weather(df):
    """Equal-weight mandals within districts, then equal-weight reporting districts."""
    mandal = df.groupby(["date","district","mandal"], as_index=False)[METRICS].mean()
    district = mandal.groupby(["date","district"], as_index=False)[METRICS].mean()
    state = district.groupby("date")[METRICS].mean().sort_index()
    state["reporting_districts"] = district.groupby("date")["district"].nunique()
    state["rain_reporting_districts"] = district.groupby("date")["rain_mm"].count()
    return mandal, district, state
