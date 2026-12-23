# Pokémon ETL project

This is a small student-style example of an ETL pipeline and dashboard. It uses a small Pokémon CSV included in `data/`, DuckDB SQL, and Streamlit. It does not use pandas.

## What ETL means

- **Extract**: read the starting CSV into DuckDB.
- **Transform**: tidy names and types and add a `total_stats` column.
- **Load**: save the result into the gold files for the dashboard.

Bronze, silver, and gold are the three data layers in this example:

- `bronze/pokemon_bronze.parquet` is the raw copy.
- `silver/pokemon_silver.parquet` is cleaned Pokémon data.
- `gold/` contains the cleaned detail file and a summary by primary type.

The CSV is a small sample for the activity, not a complete Pokédex.

## Run it

Open a terminal in this folder and run:

```bash
pip install -r requirements.txt
python etl.py
streamlit run app.py
```

The dashboard opens in a browser. Run `python etl.py` again after changing the source CSV.

## Project files

- `data/pokemon.csv` — source data
- `etl.py` — short ETL pipeline with SQL queries
- `app.py` — dashboard that reads the gold files
- `bronze/`, `silver/`, `gold/` — created when the pipeline runs

