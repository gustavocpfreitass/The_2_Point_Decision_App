# Data Loader - Load the historical decision matrix

from pathlib import Path
import pandas as pd


# Define the project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Define the historical decision matrix path
DATA_PATH = PROJECT_ROOT / "data" / "decision_matrix.parquet"


def load_decision_matrix():
    """
    Load the historical Win Probability decision matrix.
    """

    # Check whether the data file exists
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Decision matrix not found: {DATA_PATH}"
        )

    # Load the Parquet file
    df = pd.read_parquet(DATA_PATH)

    # Return the loaded dataset
    return df
