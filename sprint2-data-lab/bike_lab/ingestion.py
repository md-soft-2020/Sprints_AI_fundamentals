import pandas as pd
import sys
from pathlib import Path


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent  # sprint2-data-lab
    file_path = base_dir / "data" / "observations.csv"
    data = load_observations(file_path)
    print(data.head())

def load_observations(file_path: str | Path) -> pd.DataFrame:
    try:
        path = Path(file_path)
        suffix = path.suffix.lower()
        if suffix not in [".csv", ".json"] == False:
            sys.exit("Your file should be a csv or a json file")
        if suffix == ".csv":
            return pd.read_csv(path)
        else:
            return pd.read_json(path)
    except FileNotFoundError:
        raise("File not found")
    except ValueError:
        raise("content in the file is problematic")
    

if __name__ == "__main__":
    main()