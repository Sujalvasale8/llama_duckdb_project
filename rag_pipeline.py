from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv
from sqlalchemy import (
    create_engine, MetaData, Table, Column,
    String, Integer, Float, text
)

# LlamaIndex
from llama_index.llms.groq import Groq
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core import Settings, VectorStoreIndex
from llama_index.core.query_engine import NLSQLTableQueryEngine, RouterQueryEngine
from llama_index.core.tools import QueryEngineTool
from llama_index.core.selectors import LLMSingleSelector
from llama_index.core import SQLDatabase

import nest_asyncio
nest_asyncio.apply()

# Local modules
import knowledge_base
from trend_analysis import compute_trends

# Globals
_INITIALIZED = False
_engine = None
_router = None


# --------------------------------------------------------------------------
# 1. LOAD CSV → DuckDB
# --------------------------------------------------------------------------
def _drop_object(conn, name: str):
    """Drop a catalog object regardless of whether it exists as a TABLE or VIEW.

    DuckDB's `DROP TABLE IF EXISTS` errors when the object is a VIEW (and vice
    versa), so we look up the actual type in information_schema first.
    """
    row = conn.execute(text(
        "SELECT table_type FROM information_schema.tables "
        "WHERE table_schema='main' AND table_name=:n"
    ), {"n": name}).fetchone()
    if row is None:
        return
    kind = "VIEW" if row[0] == "VIEW" else "TABLE"
    conn.execute(text(f'DROP {kind} IF EXISTS "{name}";'))


def _ensure_tables(engine):
    print("🔄 Loading CSV files...")

    folder = Path("data/ingres")
    if not folder.exists():
        raise RuntimeError("❌ Folder data/ingres does NOT exist")

    pattern = str(folder / "groundwater_*.csv")
    if not any(folder.glob("groundwater_*.csv")):
        raise RuntimeError("❌ No groundwater CSV files found in data/ingres/")

    with engine.begin() as conn:
        _drop_object(conn, "assessments_geo")
        _drop_object(conn, "assessments")
        conn.execute(text(f"""
            CREATE TABLE assessments AS
            SELECT * FROM read_csv_auto(
                '{pattern}',
                HEADER=TRUE,
                UNION_BY_NAME=TRUE,
                FILENAME=FALSE
            );
        """))

        # Exclude place_mapping.csv from the glob — load it separately
        mapping_path = Path("Data/ingres/place_mapping.csv")
        if mapping_path.exists():
            _drop_object(conn, "place_mapping")
            conn.execute(text(f"""
                CREATE TABLE place_mapping AS
                SELECT * FROM read_csv_auto(
                    '{mapping_path}',
                    HEADER=TRUE
                );
            """))
            map_count = conn.execute(text("SELECT COUNT(*) FROM place_mapping")).scalar()
            print(f"📍 Loaded {map_count} place mappings (state/district)")

            # Create materialized table joining assessments with place_mapping
            conn.execute(text("""
                CREATE TABLE assessments_geo AS
                SELECT
                    a.*,
                    COALESCE(m.state, 'Unknown') AS state,
                    COALESCE(m.district, 'Unknown') AS district
                FROM assessments a
                LEFT JOIN place_mapping m ON LOWER(a.place) = LOWER(m.place);
            """))
            print("🗺️  Created assessments_geo table with state/district")
        else:
            print("⚠️  place_mapping.csv not found — state/district queries won't work")
            print("   Run: python generate_place_mapping.py")
            # Create a basic table without mapping
            conn.execute(text("""
                CREATE TABLE assessments_geo AS
                SELECT a.*, 'Unknown' AS state, 'Unknown' AS district
                FROM assessments a;
            """))

        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS chat_logs (
                session_id VARCHAR,
                role VARCHAR,
                content TEXT,
                sql_query TEXT,
                latency_ms INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))

        count = conn.execute(text("SELECT COUNT(*) FROM assessments")).scalar()
        print(f"✅ Loaded {count} rows into assessments")

    # Compute trends
    print("📊 Computing per-place trends...")
    compute_trends(engine)


# --------------------------------------------------------------------------
# 2. Build Metadata by Hand (no SQLAlchemy reflection)
# --------------------------------------------------------------------------
def _build_metadata(engine):
    metadata = MetaData()

    # Build metadata for assessments_geo view
    with engine.begin() as conn:
        rows = conn.execute(text("PRAGMA table_info('assessments')")).fetchall()

    cols = []
    for _, name, dtype, *_ in rows:
        dtype = dtype.upper()
        if "INT" in dtype:
            cols.append(Column(name, Integer))
        elif "DOUBLE" in dtype or "FLOAT" in dtype:
            cols.append(Column(name, Float))
        else:
            cols.append(Column(name, String))

    # Add state and district columns from the view
    cols.append(Column("state", String))
    cols.append(Column("district", String))

    Table("assessments_geo", metadata, *cols)

    # Build metadata for place_trends table
    trend_cols = [
        Column("place", String),
        Column("years_of_data", Integer),
        Column("extraction_slope", Float),
        Column("recharge_slope", Float),
        Column("rainfall_slope", Float),
        Column("trend_direction", String),
        Column("projected_deficit", Float),
        Column("latest_status", String),
    ]
    Table("place_trends", metadata, *trend_cols)

    return metadata


# --------------------------------------------------------------------------
# 3. INITIALIZE MODELS
# --------------------------------------------------------------------------
async def _init_models():
    global _INITIALIZED
    if _INITIALIZED:
        return

    load_dotenv()

    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key:
        raise RuntimeError("❌ No GROQ_API_KEY found in .env")

    print("🔑 Groq API key loaded")

    Settings.llm = Groq(
        model="llama-3.3-70b-versatile",
        api_key=groq_key,
    )

    Settings.embed_model = HuggingFaceEmbedding(
        model_name="BAAI/bge-small-en-v1.5"
    )

    print("🤖 Models initialized")
    _INITIALIZED = True


# --------------------------------------------------------------------------
# 4. BUILD ROUTER
# --------------------------------------------------------------------------

TABLE_CONTEXT = """
You have access to TWO tables in a DuckDB database:

=== TABLE 1: assessments_geo ===
India's groundwater assessment data at the block/taluk level for years 2021-2024.
21,142 rows across 7,134 unique places, with state and district mapping.

Columns:
- place (VARCHAR): Name of the block/taluk/area (e.g. 'waraseoni', 'abohar').
- state (VARCHAR): Indian state the place belongs to (e.g. 'Rajasthan', 'Tamil Nadu', 'Punjab').
- district (VARCHAR): District the place belongs to (e.g. 'Nagpur', 'Coimbatore').
- rainfall (DOUBLE): Annual rainfall in millimeters (mm).
- groundwater_refilled_total (DOUBLE): Total annual groundwater recharge in hectare-meters (ham).
- groundwater_refilled_irrigated (DOUBLE): Groundwater recharge from irrigated land areas in ham.
- groundwater_refilled_nonirrigated (DOUBLE): Groundwater recharge from non-irrigated land areas in ham.
- groundwater_used_total (DOUBLE): Total annual groundwater extraction/usage in ham.
- groundwater_used_nonirrigated (DOUBLE): Groundwater used for non-irrigation purposes in ham.
- groundwater_status (VARCHAR): Classification of groundwater condition. Values: 'safe', 'semi_critical', 'critical', 'over_exploited', 'hilly area', 'Hilly Area', 'salinity', 'unknown'.
- land_irrigated (DOUBLE): Irrigated land area in hectares.
- land_nonirrigated (DOUBLE): Non-irrigated land area in hectares.
- land_total (DOUBLE): Total land area in hectares.
- year (INTEGER): Assessment year (2021, 2022, 2023, or 2024).

=== TABLE 2: place_trends ===
Pre-computed trend analysis for each place based on data across years.

Columns:
- place (VARCHAR): Name of the place (same as in assessments_geo).
- years_of_data (INTEGER): How many years of data this place has (1-4).
- extraction_slope (DOUBLE): Change in groundwater extraction per year (ham/year). Positive = increasing extraction.
- recharge_slope (DOUBLE): Change in groundwater recharge per year (ham/year). Positive = increasing recharge.
- rainfall_slope (DOUBLE): Change in rainfall per year (mm/year).
- trend_direction (VARCHAR): Overall trend. Values: 'improving', 'stable', 'declining', 'rapidly_declining', 'insufficient_data'.
- projected_deficit (DOUBLE): Projected gap between extraction and recharge for the next year (ham).
- latest_status (VARCHAR): Most recent groundwater_status for this place.

=== QUERY RULES ===
- Use assessments_geo for current data, filtering, aggregation, state/district queries.
- Use place_trends for trend analysis, forecasting, which places are getting worse/better.
- You CAN JOIN assessments_geo with place_trends ON place.
- groundwater_status values are case-sensitive: 'safe', 'semi_critical', 'critical', 'over_exploited'.
- Use DISTINCT when counting unique places.
- State names are proper case (e.g. 'Rajasthan', 'Tamil Nadu', 'Uttar Pradesh').
- For state-level queries, GROUP BY state.
- Some state values may be 'Unknown' if mapping was unavailable.
"""


async def build_router():
    global _engine, _router

    await _init_models()

    if _engine is None:
        _engine = create_engine("duckdb:///ingres.duckdb")
        _ensure_tables(_engine)

    # Build metadata manually
    metadata = _build_metadata(_engine)

    # Prevent SQLDatabase from calling metadata.reflect()
    metadata.reflect = lambda *args, **kwargs: None

    # Create SQLDatabase with both tables
    sql_db = SQLDatabase(
        _engine,
        metadata=metadata,
        include_tables=["assessments_geo", "place_trends"]
    )

    base_sql = NLSQLTableQueryEngine(
        sql_database=sql_db,
        tables=["assessments_geo", "place_trends"],
        context_str_prefix=TABLE_CONTEXT,
    )

    sql_tool = QueryEngineTool.from_defaults(
        query_engine=base_sql,
        description=(
            "Use this tool for ANY question about groundwater data, statistics, places, "
            "states, districts, rainfall, recharge, extraction, land area, groundwater status, "
            "trends, forecasting, which places are improving or declining, or projected deficits. "
            "This queries the database with SQL."
        ),
    )

    # Load all knowledge base documents
    glossary_docs = knowledge_base.get_all_documents()
    vect_engine = VectorStoreIndex.from_documents(glossary_docs).as_query_engine()

    vect_tool = QueryEngineTool.from_defaults(
        query_engine=vect_engine,
        description=(
            "Use this tool for conceptual/definition questions about: groundwater terms and status categories, "
            "water quality parameters (pH, TDS, fluoride, arsenic, nitrate, iron), "
            "WHO/BIS drinking water standards, regional water quality issues in India, "
            "aquifer types (alluvial, basaltic, crystalline, laterite), well types (dug well, tube well, borewell), "
            "trend interpretation, remediation methods, or general dataset information. "
            "Do NOT use this for data queries — use the SQL tool instead."
        ),
    )

    _router = RouterQueryEngine(
        selector=LLMSingleSelector.from_defaults(),
        query_engine_tools=[sql_tool, vect_tool]
    )

    return _router


# --------------------------------------------------------------------------
# PUBLIC API
# --------------------------------------------------------------------------
async def get_router():
    global _router
    if _router is None:
        _router = await build_router()
    return _router


async def aquery(q: str) -> Dict[str, Any]:
    router = await get_router()
    res = await router.aquery(q)
    return {
        "response": str(res),
        "sql_query": res.metadata.get("sql_query") if hasattr(res, "metadata") else None
    }
