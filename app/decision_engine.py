
# Decision Engine - Historical Decision Lookup
# Import pandas for handling missing historical values
import pandas as pd

def classify_decision(mean_wp_diff, threshold=0.005):
    """
    Classify the historical advantage between the two conversion options.
    """

    # Check whether the WP difference is available
    if mean_wp_diff is None:
        return "Insufficient Data"

    # Classify the decision using the predefined threshold
    if mean_wp_diff < -threshold:
        return "Extra Point Advantage"

    if mean_wp_diff > threshold:
        return "Two-Point Advantage"

    return "Neutral"


def classify_sample_support(sample_size):
    """
    Classify the amount of historical observations supporting the estimate.
    """

    # Handle combinations without historical observations
    if sample_size == 0:
        return "No Observations"

    if sample_size == 1:
        return "Very Low"

    if sample_size <= 5:
        return "Low"

    if sample_size <= 10:
        return "Moderate"

    if sample_size <= 25:
        return "Good"

    if sample_size <= 50:
        return "Strong"

    if sample_size <= 100:
        return "Very Strong"

    return "Extensive"


def get_historical_decision(
    df_matrix,
    score_diff,
    time_remaining_minute_bin
):
    """
    Retrieve the historical decision estimate for a specific game state.
    """

    # Filter the historical matrix by the requested game state
    result = df_matrix[
        (df_matrix["scoring_team_pre_conversion_score_diff"] == score_diff)
        & (df_matrix["time_remaining_minute_bin"] == time_remaining_minute_bin)
    ]

    # Check whether the requested game state exists
    if result.empty:
        return {
            "decision": "Insufficient Data",
            "mean_two_pt_wp": None,
            "mean_xp_wp": None,
            "mean_wp_diff": None,
            "sample_size": 0,
            "sample_support": "No Observations"
        }

    # Extract the matching historical record
    row = result.iloc[0]

    # Extract the historical estimates and sample size
    mean_two_pt_wp = float(row["mean_two_pt_wp"])
    mean_xp_wp = float(row["mean_xp_wp"])
    mean_wp_diff = float(row["mean_wp_diff"])
    sample_size = int(row["sample_size"])

    # Check whether historical estimates are available
    if sample_size == 0 or pd.isna(mean_wp_diff):
        return {
            "decision": "Insufficient Data",
            "mean_two_pt_wp": None,
            "mean_xp_wp": None,
            "mean_wp_diff": None,
            "sample_size": sample_size,
            "sample_support": "No Observations"
        }

    # Classify the historical decision and sample support
    decision = classify_decision(mean_wp_diff)
    sample_support = classify_sample_support(sample_size)

    # Return the complete historical decision result
    return {
        "decision": decision,
        "mean_two_pt_wp": mean_two_pt_wp,
        "mean_xp_wp": mean_xp_wp,
        "mean_wp_diff": mean_wp_diff,
        "sample_size": sample_size,
        "sample_support": sample_support
    }


# Calculate the game state before the conversion attempt

def calculate_game_state(
    home_score,
    away_score,
    scoring_team,
    quarter,
    minutes_remaining,
    seconds_remaining
):
    """
    Calculate the scoring team's pre-conversion score difference
    and the total regulation time remaining.
    """

    # Calculate the scoring team's score difference before conversion
    if scoring_team == "Home Team":
        score_diff = home_score - away_score
    else:
        score_diff = away_score - home_score

    # Calculate the total seconds remaining in regulation
    quarters_after_current = 4 - quarter

    total_seconds_remaining = (
        quarters_after_current * 900
        + minutes_remaining * 60
        + seconds_remaining
    )

    # Convert remaining time into a one-minute bin
    time_remaining_minute_bin = min(
        total_seconds_remaining // 60,
        59
    )

    # Return the calculated game state
    return {
        "score_diff": int(score_diff),
        "time_remaining_minute_bin": int(time_remaining_minute_bin),
        "total_seconds_remaining": int(total_seconds_remaining)
    }
