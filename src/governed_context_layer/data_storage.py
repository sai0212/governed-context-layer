
from pathlib import Path

import pandas as pd


def write_parquet_datasets(datasets, output_dir):
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    for name, df in datasets.items():
        file_path = output_path / f"{name}.parquet"
        df.to_parquet(file_path, index=False)
        print(f"Wrote {name}: {len(df):,} rows -> {file_path}")

def read_parquet_datasets(input_dir):
    input_path = Path(input_dir)
    datasets = {}

    for file_path in input_path.glob("*.parquet"):
        df = pd.read_parquet(file_path)
        datasets[file_path.stem] = df
        print(f"Read {file_path.stem}: {len(df):,} rows")

    return datasets