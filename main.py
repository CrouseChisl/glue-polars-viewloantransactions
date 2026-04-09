import polars as pl
import duckdb
from pathlib import Path

# Test duckdb tablle
connection_obj = duckdb.connect('test.duckdb')

statement = "SELECT * FROM test"
df = pl.read_database(query=statement, connection=connection_obj)

print(df)

output_directory = Path("parquit-output")

# Column for filtering by date
date_column = "PostDate"

# Write each partition to its own file
partitions = (
    df
    .with_columns([
        pl.col(date_column).dt.year().alias("_year"),
        pl.col(date_column).dt.month().alias("_month"),
    ])
    .partition_by(["_year", "_month"], as_dict=True)
)

for (year, month), partition_df in partitions.items():
    # Drop the helper columns before writing
    partition_df = partition_df.drop(["_year", "_month"])

    path = output_directory / f"{year}-{month}"
    path.mkdir(parents=True, exist_ok=True)

    partition_df.write_parquet(path / "data.parquet")

connection_obj.close()