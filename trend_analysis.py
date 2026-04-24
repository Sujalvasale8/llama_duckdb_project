"""Per-place groundwater trend analysis.

Computes linear regression slopes and trend direction for each place
using data across years 2021-2024. Results are stored in a DuckDB table.
"""

from __future__ import annotations

import numpy as np
from sqlalchemy import text


def compute_trends(engine) -> None:
    """Compute per-place trends and store in `place_trends` table."""

    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS place_trends;"))

        # Fetch per-place yearly data
        rows = conn.execute(text("""
            SELECT
                place,
                year,
                groundwater_used_total,
                groundwater_refilled_total,
                rainfall,
                groundwater_status
            FROM assessments
            ORDER BY place, year
        """)).fetchall()

    # Group by place
    place_data: dict[str, list] = {}
    for place, year, used, refilled, rain, status in rows:
        place_data.setdefault(place, []).append({
            "year": int(year) if year else 0,
            "used": float(used) if used else 0.0,
            "refilled": float(refilled) if refilled else 0.0,
            "rainfall": float(rain) if rain else 0.0,
            "status": status or "unknown",
        })

    results = []
    for place, records in place_data.items():
        n = len(records)
        if n < 2:
            # Not enough data for trend
            results.append({
                "place": place,
                "years_of_data": n,
                "extraction_slope": 0.0,
                "recharge_slope": 0.0,
                "rainfall_slope": 0.0,
                "trend_direction": "insufficient_data",
                "projected_deficit": 0.0,
                "latest_status": records[-1]["status"],
            })
            continue

        years = np.array([r["year"] for r in records], dtype=float)
        used = np.array([r["used"] for r in records], dtype=float)
        refilled = np.array([r["refilled"] for r in records], dtype=float)
        rainfall = np.array([r["rainfall"] for r in records], dtype=float)

        # Simple linear regression: slope = cov(x,y) / var(x)
        ext_slope = _slope(years, used)
        rech_slope = _slope(years, refilled)
        rain_slope = _slope(years, rainfall)

        # Project next year values
        next_year = years.max() + 1
        proj_used = used.mean() + ext_slope * (next_year - years.mean())
        proj_refilled = refilled.mean() + rech_slope * (next_year - years.mean())
        proj_deficit = max(0.0, proj_used - proj_refilled)

        # Classify trend direction based on deficit trend
        deficits = used - refilled
        deficit_slope = _slope(years, deficits)

        if deficit_slope < -50:
            direction = "improving"
        elif deficit_slope < 20:
            direction = "stable"
        elif deficit_slope < 100:
            direction = "declining"
        else:
            direction = "rapidly_declining"

        results.append({
            "place": place,
            "years_of_data": n,
            "extraction_slope": round(ext_slope, 2),
            "recharge_slope": round(rech_slope, 2),
            "rainfall_slope": round(rain_slope, 2),
            "trend_direction": direction,
            "projected_deficit": round(proj_deficit, 2),
            "latest_status": records[-1]["status"],
        })

    # Write results to DuckDB
    _store_results(engine, results)
    print(f"📊 Computed trends for {len(results)} places")


def _slope(x: np.ndarray, y: np.ndarray) -> float:
    """Compute linear regression slope. Returns 0 if variance is zero."""
    var_x = np.var(x)
    if var_x == 0:
        return 0.0
    return float(np.cov(x, y, ddof=0)[0, 1] / var_x)


def _store_results(engine, results: list[dict]) -> None:
    """Insert trend results into DuckDB."""
    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE place_trends (
                place VARCHAR,
                years_of_data INTEGER,
                extraction_slope DOUBLE,
                recharge_slope DOUBLE,
                rainfall_slope DOUBLE,
                trend_direction VARCHAR,
                projected_deficit DOUBLE,
                latest_status VARCHAR
            );
        """))

        for r in results:
            conn.execute(text("""
                INSERT INTO place_trends VALUES
                (:place, :years_of_data, :extraction_slope, :recharge_slope,
                 :rainfall_slope, :trend_direction, :projected_deficit, :latest_status)
            """), r)
