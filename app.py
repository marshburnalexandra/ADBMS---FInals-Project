from pathlib import Path
import duckdb
import streamlit as st


ROOT = Path(__file__).parent
GOLD = ROOT / "gold"

st.set_page_config(page_title="Pokémon Stats", page_icon="⚡", layout="wide")
st.title("Pokémon Stats Dashboard")
st.write("A small dashboard built from the gold stage of a DuckDB ETL pipeline.")

if not (GOLD / "pokemon_gold.parquet").exists():
    st.info("Run `python etl.py` first to create the dashboard data.")
else:
    db = duckdb.connect()
    gold_path = (GOLD / "pokemon_gold.parquet").as_posix()
    summary_path = (GOLD / "type_summary.csv").as_posix()

    # Use SQL to get a few easy dashboard numbers.
    numbers = db.execute(f"""
        SELECT COUNT(*), ROUND(AVG(total_stats), 1), MAX(total_stats)
        FROM read_parquet('{gold_path}')
    """).fetchone()

    col1, col2, col3 = st.columns(3)
    col1.metric("Pokémon in dataset", numbers[0])
    col2.metric("Average total stats", numbers[1])
    col3.metric("Highest total stats", numbers[2])

    st.subheader("Pokémon by primary type")
    chart_rows = db.execute(f"""
        SELECT type1, pokemon_count
        FROM read_csv_auto('{summary_path}')
        ORDER BY pokemon_count DESC, type1
    """).fetchall()
    chart_data = {"Type": [row[0] for row in chart_rows],
                  "Count": [row[1] for row in chart_rows]}
    st.bar_chart(chart_data, x="Type", y="Count")

    st.subheader("Find a Pokémon")
    search = st.text_input("Name contains", "")
    safe_search = search.replace("'", "''")
    pokemon_rows = db.execute(f"""
        SELECT name, type1, type2, hp, attack, defense, total_stats
        FROM read_parquet('{gold_path}')
        WHERE LOWER(name) LIKE LOWER('%{safe_search}%')
        ORDER BY total_stats DESC
    """).fetchall()
    st.table({"Name": [r[0] for r in pokemon_rows],
              "Type 1": [r[1] for r in pokemon_rows],
              "Type 2": [r[2] or "-" for r in pokemon_rows],
              "HP": [r[3] for r in pokemon_rows],
              "Attack": [r[4] for r in pokemon_rows],
              "Defense": [r[5] for r in pokemon_rows],
              "Total stats": [r[6] for r in pokemon_rows]})
    db.close()

