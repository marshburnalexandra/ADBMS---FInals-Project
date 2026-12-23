from pathlib import Path
import duckdb


ROOT = Path(__file__).parent
DATA = ROOT / "data"
BRONZE = ROOT / "bronze"
SILVER = ROOT / "silver"
GOLD = ROOT / "gold"


def main():
    # Make the folders that hold each pipeline stage.
    for folder in [BRONZE, SILVER, GOLD]:
        folder.mkdir(exist_ok=True)

    db = duckdb.connect()

    # EXTRACT: read the starting CSV into a DuckDB table.
    source_file = (DATA / "pokemon.csv").as_posix()
    db.execute(f"CREATE TABLE pokemon_raw AS SELECT * FROM read_csv_auto('{source_file}')")

    # BRONZE: save a copy of the source data as it came in.
    bronze_file = (BRONZE / "pokemon_bronze.parquet").as_posix()
    (BRONZE / "pokemon_bronze.parquet").unlink(missing_ok=True)
    db.execute(f"COPY pokemon_raw TO '{bronze_file}' (FORMAT PARQUET)")

    # TRANSFORM: trim names, standardize types, and calculate total stats.
    db.execute("""
        CREATE TABLE pokemon_clean AS
        SELECT
            id,
            TRIM(name) AS name,
            TRIM(type1) AS type1,
            CASE WHEN type2 IS NULL OR TRIM(type2) = '' THEN NULL
                 ELSE TRIM(type2) END AS type2,
            hp, attack, defense, special_attack, special_defense, speed,
            hp + attack + defense + special_attack + special_defense + speed AS total_stats
        FROM pokemon_raw
        WHERE name IS NOT NULL AND TRIM(name) <> ''
    """)

    # SILVER: save the cleaned Pokémon rows.
    silver_file = (SILVER / "pokemon_silver.parquet").as_posix()
    (SILVER / "pokemon_silver.parquet").unlink(missing_ok=True)
    db.execute(f"COPY pokemon_clean TO '{silver_file}' (FORMAT PARQUET)")

    # GOLD: one summary row per primary type for the dashboard.
    summary_file = (GOLD / "type_summary.csv").as_posix()
    (GOLD / "type_summary.csv").unlink(missing_ok=True)
    db.execute(f"""
        COPY (
            SELECT type1, COUNT(*) AS pokemon_count,
                   ROUND(AVG(total_stats), 1) AS average_total_stats,
                   MAX(total_stats) AS strongest_total_stats
            FROM pokemon_clean
            GROUP BY type1
            ORDER BY pokemon_count DESC, type1
        ) TO '{summary_file}' (HEADER, DELIMITER ',')
    """)

    # Keep a gold-level detail file too, for the table in the dashboard.
    details_file = (GOLD / "pokemon_gold.parquet").as_posix()
    (GOLD / "pokemon_gold.parquet").unlink(missing_ok=True)
    db.execute(f"COPY pokemon_clean TO '{details_file}' (FORMAT PARQUET)")

    print("Done! Bronze, silver, and gold files are ready.")
    db.close()


if __name__ == "__main__":
    main()

