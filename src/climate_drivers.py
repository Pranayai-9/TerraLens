"""Separate Climate Drivers & Seasonal Risk Context module (ENSO, IOD, MJO, Indian Monsoon).

IMPORTANT: This module is strictly contextual and does NOT feed into local neighbourhood risk scores.
"""

from typing import Any, Dict

import numpy as np
import pandas as pd

from src.config import DATA_RAW_DIR


def classify_enso(nino34: float) -> str:
    """Classify ENSO state from Niño 3.4 SST anomaly (°C)."""
    if nino34 >= 1.5:
        return "Strong El Niño"
    if nino34 >= 0.5:
        return "El Niño"
    if nino34 <= -1.5:
        return "Strong La Niña"
    if nino34 <= -0.5:
        return "La Niña"
    return "ENSO Neutral"


def classify_iod(dmi: float) -> str:
    """Classify Indian Ocean Dipole (IOD) state from Dipole Mode Index (°C)."""
    if dmi >= 0.4:
        return "Positive IOD"
    if dmi <= -0.4:
        return "Negative IOD"
    return "Neutral IOD"


def load_climate_drivers_context() -> Dict[str, Any]:
    """Load NOAA Niño 3.4, IOD DMI, and compute Bengaluru seasonal rainfall context."""
    nino_df = pd.read_csv(DATA_RAW_DIR / "noaa_nino34.csv", parse_dates=["date"])
    dmi_df = pd.read_csv(DATA_RAW_DIR / "noaa_iod_dmi.csv", parse_dates=["date"])
    daily_df = pd.read_csv(DATA_RAW_DIR / "bengaluru_climate_daily.csv", parse_dates=["date"])

    latest_nino = nino_df.sort_values("date").iloc[-1]
    latest_dmi = dmi_df.sort_values("date").iloc[-1]

    nino_val = float(latest_nino["nino34_anom_c"])
    dmi_val = float(latest_dmi["dmi_c"])
    enso_state = classify_enso(nino_val)
    iod_state = classify_iod(dmi_val)

    # Compute Bengaluru JJAS (June-Sept) monsoon rainfall vs Niño 3.4 correlation (2015-2025)
    daily_df["year"] = daily_df["date"].dt.year
    daily_df["month"] = daily_df["date"].dt.month
    jjas = daily_df[daily_df["month"].isin([6, 7, 8, 9])].groupby("year")["precip_mm"].sum().reset_index()
    jjas.rename(columns={"precip_mm": "jjas_precip_mm"}, inplace=True)

    nino_jjas = (
        nino_df[nino_df["month"].isin([6, 7, 8, 9])]
        .groupby("year")["nino34_anom_c"]
        .mean()
        .reset_index()
    )
    merged = jjas.merge(nino_jjas, on="year", how="inner")
    corr = float(merged["jjas_precip_mm"].corr(merged["nino34_anom_c"])) if len(merged) >= 3 else 0.0

    # Scientific interpretation message
    interpretation = (
        f"Latest ocean-atmosphere indices show **{enso_state}** (Niño 3.4 = {nino_val:+.2f}°C as of "
        f"{latest_nino['date'].strftime('%b %Y')}) and **{iod_state}** (DMI = {dmi_val:+.2f}°C as of "
        f"{latest_dmi['date'].strftime('%b %Y')}). "
        "Historical research links El Niño to an elevated probability of below-normal Indian Summer Monsoon rainfall, "
        "while a Positive IOD or active MJO phase can partially counteract rainfall suppression. "
        "Crucially, even during El Niño or below-normal seasonal rainfall years, localised extreme convective storms "
        "over impervious Bengaluru neighbourhoods can still trigger severe urban waterlogging."
    )

    return {
        "nino_df": nino_df,
        "dmi_df": dmi_df,
        "jjas_enso_merged": merged,
        "latest_nino34": round(nino_val, 2),
        "latest_nino_date": latest_nino["date"].strftime("%Y-%m"),
        "enso_state": enso_state,
        "latest_dmi": round(dmi_val, 2),
        "latest_dmi_date": latest_dmi["date"].strftime("%Y-%m"),
        "iod_state": iod_state,
        "jjas_nino_corr": round(corr, 3) if not np.isnan(corr) else 0.0,
        "interpretation": interpretation,
    }
