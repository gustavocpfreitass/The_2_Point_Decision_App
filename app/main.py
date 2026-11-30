
# Main - The 2-Point Decision Application

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from matplotlib.colors import TwoSlopeNorm, LogNorm
from matplotlib.patches import Patch

from data_loader import load_decision_matrix
from decision_engine import (
    get_historical_decision,
    calculate_game_state
)


# Configure the application page
st.set_page_config(
    page_title="The 2-Point Decision",
    page_icon="🏈",
    layout="wide"
)


# Define sample support descriptions
support_descriptions = {
    "Very Low": {
        "range": "1 observation",
        "short": "Very limited historical support",
        "description": (
            "Only 1 historical observation is available for this game "
            "situation. The estimates have very limited historical support."
        )
    },
    "Low": {
        "range": "2–5 observations",
        "short": "Limited historical support",
        "description": (
            "Only 2 to 5 historical observations are available for this "
            "game situation. The estimates should be interpreted with caution."
        )
    },
    "Moderate": {
        "range": "6–10 observations",
        "short": "Moderate historical support",
        "description": (
            "Between 6 and 10 historical observations are available "
            "for this game situation."
        )
    },
    "Good": {
        "range": "11–25 observations",
        "short": "Good historical support",
        "description": (
            "Between 11 and 25 historical observations are available "
            "for this game situation."
        )
    },
    "Strong": {
        "range": "26–50 observations",
        "short": "Strong historical support",
        "description": (
            "Between 26 and 50 historical observations are available "
            "for this game situation."
        )
    },
    "Very Strong": {
        "range": "51–100 observations",
        "short": "Very strong historical support",
        "description": (
            "Between 51 and 100 historical observations are available "
            "for this game situation."
        )
    },
    "Extensive": {
        "range": "More than 100 observations",
        "short": "Extensive historical sample",
        "description": (
            "More than 100 historical observations are available "
            "for this game situation."
        )
    },
    "No Observations": {
        "range": "0 observations",
        "short": "No historical support",
        "description": (
            "No historical observations are available for this game situation."
        )
    }
}


# Display the application header
st.title("🏈 The 2-Point Decision")

st.markdown(
    """
    ### College Football Decision Support Tool

    Analyze post-touchdown decisions using historical
    Win Probability data from college football.
    """
)

st.divider()


# Create the application tabs
tab_decision, tab_heatmaps, tab_about = st.tabs(
    ["Decision Analysis", "Historical Heatmaps", "About the Project"]
)


# ============================================================
# TAB 1 - DECISION ANALYSIS
# ============================================================

with tab_decision:

    # Collect the game situation
    st.subheader("Game Situation")

    st.info(
        "Enter the scoreboard after the touchdown but before "
        "the conversion attempt."
    )

    col1, col2 = st.columns(2)

    with col1:
        home_score = st.number_input(
            "Home Team Score",
            min_value=0,
            value=7,
            step=1
        )

        away_score = st.number_input(
            "Away Team Score",
            min_value=0,
            value=0,
            step=1
        )

    with col2:
        scoring_team = st.selectbox(
            "Which team scored the touchdown?",
            options=["Home Team", "Away Team"]
        )

        quarter = st.selectbox(
            "Quarter",
            options=[1, 2, 3, 4],
            format_func=lambda q: (
                f"{q}{'st' if q == 1 else 'nd' if q == 2 else 'rd' if q == 3 else 'th'} Quarter"
            )
        )

    # Collect the game clock
    st.subheader("Game Clock")

    time_col1, time_col2 = st.columns(2)

    with time_col1:
        minutes_remaining = st.number_input(
            "Minutes Remaining in Quarter",
            min_value=0,
            max_value=15,
            value=10,
            step=1
        )

    with time_col2:
        seconds_remaining = st.number_input(
            "Seconds Remaining",
            min_value=0,
            max_value=59,
            value=0,
            step=1
        )

    # Validate the game clock
    valid_game_clock = not (
        minutes_remaining == 15 and seconds_remaining > 0
    )

    if not valid_game_clock:
        st.warning(
            "A quarter cannot have more than 15:00 remaining. "
            "Please correct the game clock."
        )

    st.divider()

    # Analyze the current game situation
    if st.button(
        "Analyze Decision",
        type="primary",
        width="stretch",
        disabled=not valid_game_clock
    ):

        try:
            # Calculate the game state before the conversion attempt
            game_state = calculate_game_state(
                home_score,
                away_score,
                scoring_team,
                quarter,
                minutes_remaining,
                seconds_remaining
            )

            # Load the historical decision matrix
            df_matrix = load_decision_matrix()

            # Retrieve the historical decision
            result = get_historical_decision(
                df_matrix,
                game_state["score_diff"],
                game_state["time_remaining_minute_bin"]
            )

            # Extract the historical results
            decision = result["decision"]
            sample_support = result["sample_support"]
            sample_size = result["sample_size"]

            # Display the calculated game state
            st.subheader("Calculated Game State")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Score Difference",
                f"{game_state['score_diff']:+d}"
            )

            col2.metric(
                "Time Remaining in Quarter",
                f"{minutes_remaining:02d}:{seconds_remaining:02d}"
            )

            col3.metric(
                "Total Game Time Remaining",
                f"{game_state['total_seconds_remaining'] // 60:02d}:"
                f"{game_state['total_seconds_remaining'] % 60:02d}"
            )

            st.caption(
                "Total game time includes the remaining time in the current "
                "quarter and all subsequent regulation quarters."
            )

            st.divider()

            # Display the historical decision analysis
            st.subheader("Decision Analysis")

            limited_support = sample_support in ["Very Low", "Low"]

            # Display the recommendation
            if decision == "Extra Point Advantage":

                if limited_support:
                    st.warning(
                        "### HISTORICAL ESTIMATE FAVORS EXTRA POINT\n\n"
                        "The historical estimate favors the Extra Point, "
                        "but the available sample support is limited."
                    )
                else:
                    st.success(
                        "### GO FOR EXTRA POINT\n\n"
                        "Historical data indicates a higher estimated "
                        "Win Probability for the Extra Point option."
                    )

                recommendation_explanation = (
                    "The Extra Point option presented a higher estimated "
                    "Win Probability in comparable historical game situations."
                )

            elif decision == "Two-Point Advantage":

                if limited_support:
                    st.warning(
                        "### HISTORICAL ESTIMATE FAVORS TWO-POINT\n\n"
                        "The historical estimate favors the Two-Point option, "
                        "but the available sample support is limited."
                    )
                else:
                    st.success(
                        "### GO FOR TWO\n\n"
                        "Historical data indicates a higher estimated "
                        "Win Probability for the Two-Point option."
                    )

                recommendation_explanation = (
                    "The Two-Point option presented a higher estimated "
                    "Win Probability in comparable historical game situations."
                )

            elif decision == "Neutral":

                st.info(
                    "### NO CLEAR HISTORICAL ADVANTAGE\n\n"
                    "The estimated Win Probabilities are sufficiently close "
                    "that neither option has a clear historical advantage "
                    "under the selected threshold."
                )

                recommendation_explanation = (
                    "Both options presented similar estimated Win Probabilities "
                    "in comparable historical game situations."
                )

            else:

                st.warning(
                    "### INSUFFICIENT HISTORICAL DATA\n\n"
                    "There is not enough historical information to provide "
                    "a recommendation for this game situation."
                )

                recommendation_explanation = (
                    "No reliable historical estimate is available "
                    "for this specific game situation."
                )

            st.write(recommendation_explanation)

            # Display an additional caution for limited sample support
            if limited_support and decision != "Neutral":
                st.markdown(
                    "**Use caution when interpreting this result.** "
                    f"Only {sample_size} historical observation(s) "
                    "support this estimate. It should not be treated "
                    "as a strong recommendation."
                )

            # Display the historical Win Probability estimates
            if result["mean_two_pt_wp"] is not None:

                st.subheader("Win Probability Comparison")

                result_col1, result_col2 = st.columns(2)

                with result_col1:

                    st.markdown("**TWO-POINT CONVERSION**")

                    st.metric(
                        "Estimated Win Probability",
                        f"{result['mean_two_pt_wp']:.2%}"
                    )

                    st.progress(
                        float(result["mean_two_pt_wp"]),
                        text="Two-Point Win Probability"
                    )

                with result_col2:

                    st.markdown("**EXTRA POINT**")

                    st.metric(
                        "Estimated Win Probability",
                        f"{result['mean_xp_wp']:.2%}"
                    )

                    st.progress(
                        float(result["mean_xp_wp"]),
                        text="Extra Point Win Probability"
                    )

                # Display the difference between the two options
                st.metric(
                    "Win Probability Difference",
                    f"{result['mean_wp_diff'] * 100:+.4f} percentage points",
                    help=(
                        "Calculated as Two-Point WP minus Extra Point WP. "
                        "Negative values favor the Extra Point option; "
                        "positive values favor the Two-Point option."
                    )
                )

                # Display historical evidence
                st.divider()

                st.subheader("Historical Evidence")

                support_col1, support_col2 = st.columns(2)

                support_col1.metric(
                    "Historical Observations",
                    f"{sample_size:,}"
                )

                support_col2.metric(
                    "Sample Support",
                    sample_support
                )

                # Retrieve the sample support explanation
                support_info = support_descriptions.get(
                    sample_support,
                    support_descriptions["No Observations"]
                )

                # Display the sample support explanation
                if sample_support in ["Very Low", "Low"]:
                    st.warning(
                        f"**{support_info['short']}**\n\n"
                        f"{support_info['description']}"
                    )
                else:
                    st.info(
                        f"**{support_info['short']}**\n\n"
                        f"{support_info['description']}"
                    )

                st.caption(
                    f"Classification range: {support_info['range']}."
                )

            # Explain the methodology and limitations
            st.divider()

            with st.expander("Understanding This Analysis"):

                st.markdown(
                    """
                    **Win Probability (WP)**

                    Win Probability estimates the probability of winning
                    the game from a particular game situation.

                    **Win Probability Difference**

                    Calculated as:

                    Two-Point WP minus Extra Point WP.

                    - Negative values favor the Extra Point.
                    - Positive values favor the Two-Point conversion.
                    - Values between -0.005 and +0.005 are classified as Neutral.

                    **Historical Sample Support**

                    Indicates how many historical observations support
                    the estimated values.

                    Sample support is not a statistical confidence interval
                    and does not measure statistical uncertainty.

                    **Important Limitations**

                    - Estimates are based on historical observations.
                    - Historical associations do not establish causal effects.
                    - A larger sample does not automatically eliminate
                      statistical uncertainty.
                    - The recommendation is not a guarantee of the outcome.
                    - Overtime situations are not included in this version.
                    """
                )

        except Exception as error:
            # Display unexpected errors without crashing the application
            st.error(
                f"An error occurred while analyzing the game situation: {error}"
            )


# ============================================================
# TAB 2 - HISTORICAL HEATMAPS
# ============================================================

with tab_heatmaps:

    st.subheader("Historical Decision Patterns")

    st.markdown(
        """
        Explore historical Win Probability estimates and sample support
        across different score differences and game times.
        """
    )

    try:
        # Load the original historical decision matrix
        df_heatmap = load_decision_matrix()

        # Validate the historical matrix structure
        required_columns = [
            "scoring_team_pre_conversion_score_diff",
            "time_remaining_minute_bin",
            "mean_two_pt_wp",
            "mean_xp_wp",
            "mean_wp_diff",
            "sample_size"
        ]

        missing_columns = [
            column for column in required_columns
            if column not in df_heatmap.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        if len(df_heatmap) != 1980:
            raise ValueError(
                f"Expected 1,980 matrix rows, but found {len(df_heatmap)}."
            )

        # Check whether each score-time combination is unique
        if df_heatmap.duplicated(
            subset=[
                "scoring_team_pre_conversion_score_diff",
                "time_remaining_minute_bin"
            ]
        ).any():
            raise ValueError(
                "Duplicate score-time combinations were found in the matrix."
            )

        # ====================================================
        # HISTORICAL SCENARIO EXPLORER - FIRST SECTION
        # ====================================================

        st.subheader("1. Historical Scenario Explorer")

        st.markdown(
            """
            Select a score difference and time interval to inspect
            the historical decision estimates for that game situation.

            The score difference is calculated from the perspective
            of the team that scored the touchdown, before conversion.
            """
        )

        # Create the scenario selection controls
        selector_col1, selector_col2 = st.columns(2)

        with selector_col1:
            selected_score_diff = st.selectbox(
                "Scoring Team Score Difference",
                options=list(range(-16, 17)),
                index=23,
                format_func=lambda value: f"{value:+d}"
            )

        with selector_col2:
            selected_time_bin = st.selectbox(
                "Time Remaining",
                options=list(range(59, -1, -1)),
                index=34,
                format_func=lambda value: (
                    f"{value:02d}:00–{value + 1:02d}:00"
                    if value < 59
                    else "59:00–60:00"
                )
            )

        # Retrieve the historical estimates for the selected scenario
        selected_result = get_historical_decision(
            df_heatmap,
            selected_score_diff,
            selected_time_bin
        )

        # Display the selected scenario
        st.markdown(
            f"**Selected scenario:** Score difference "
            f"{selected_score_diff:+d} | "
            f"{selected_time_bin:02d}:00–{selected_time_bin + 1:02d}:00"
        )

        # ====================================================
        # SUGGESTED DECISION
        # ====================================================

        st.markdown("### Suggested Decision Based on Historical WP")

        if selected_result["sample_size"] > 0:

            selected_decision = selected_result["decision"]
            selected_sample_size = selected_result["sample_size"]
            selected_support = selected_result["sample_support"]

            # Identify whether historical sample support is limited
            selected_limited_support = selected_support in [
                "Very Low",
                "Low"
            ]

            # Display the explicit suggested decision
            if selected_decision == "Two-Point Advantage":

                if selected_limited_support:
                    st.warning(
                        "## GO FOR TWO\n\n"
                        "The historical estimate favors the Two-Point "
                        "conversion, but the available sample support "
                        "is limited."
                    )
                else:
                    st.success(
                        "## GO FOR TWO\n\n"
                        "The Two-Point conversion has the higher "
                        "historical estimated Win Probability."
                    )

            elif selected_decision == "Extra Point Advantage":

                if selected_limited_support:
                    st.warning(
                        "## KICK THE EXTRA POINT\n\n"
                        "The historical estimate favors the Extra Point, "
                        "but the available sample support is limited."
                    )
                else:
                    st.success(
                        "## KICK THE EXTRA POINT\n\n"
                        "The Extra Point has the higher historical "
                        "estimated Win Probability."
                    )

            else:
                st.info(
                    "## NO CLEAR HISTORICAL ADVANTAGE\n\n"
                    "Neither conversion option has a clear historical "
                    "advantage under the selected ±0.005 threshold."
                )

            st.caption(
                "This is a historical estimate based on comparable game "
                "situations, not a guarantee of the best decision "
                "for every individual game."
            )

            # Display the historical Win Probability estimates
            st.markdown("### Win Probability Comparison")

            result_col1, result_col2, result_col3 = st.columns(3)

            result_col1.metric(
                "Two-Point WP",
                f"{selected_result['mean_two_pt_wp']:.2%}"
            )

            result_col2.metric(
                "Extra Point WP",
                f"{selected_result['mean_xp_wp']:.2%}"
            )

            result_col3.metric(
                "WP Difference",
                f"{selected_result['mean_wp_diff'] * 100:+.4f} pp"
            )

            # Display the historical sample support
            evidence_col1, evidence_col2 = st.columns(2)

            evidence_col1.metric(
                "Historical Observations",
                f"{selected_sample_size:,}"
            )

            evidence_col2.metric(
                "Sample Support",
                selected_support
            )

            # Explain the sample support classification
            selected_support_info = support_descriptions.get(
                selected_support,
                support_descriptions["No Observations"]
            )

            if selected_limited_support:
                st.warning(
                    f"**{selected_support_info['short']}**\n\n"
                    f"{selected_support_info['description']}"
                )
            else:
                st.info(
                    f"**{selected_support_info['short']}**\n\n"
                    f"{selected_support_info['description']}"
                )

            st.caption(
                f"Classification range: {selected_support_info['range']}. "
                "Sample support is not a statistical confidence interval."
            )

        else:
            # Explain when the selected scenario has no observations
            st.warning(
                "## NO HISTORICAL DATA AVAILABLE\n\n"
                "No historical observations are available for this "
                "score difference and time interval. No suggested "
                "decision or Win Probability estimates can be provided."
            )

            st.metric(
                "Historical Observations",
                "0"
            )

        st.divider()

        # ====================================================
        # CREATE THE HEATMAP MATRICES
        # ====================================================

        # Create the decision advantage matrix
        decision_matrix = df_heatmap.pivot(
            index="scoring_team_pre_conversion_score_diff",
            columns="time_remaining_minute_bin",
            values="mean_wp_diff"
        )

        # Create the historical sample support matrix
        sample_matrix = df_heatmap.pivot(
            index="scoring_team_pre_conversion_score_diff",
            columns="time_remaining_minute_bin",
            values="sample_size"
        )

        # Order score differences from highest to lowest
        decision_matrix = decision_matrix.sort_index(
            ascending=False
        )

        sample_matrix = sample_matrix.sort_index(
            ascending=False
        )

        # Order time bins from 60 minutes down to 0 minutes
        decision_matrix = decision_matrix.reindex(
            columns=sorted(decision_matrix.columns, reverse=True)
        )

        sample_matrix = sample_matrix.reindex(
            columns=sorted(sample_matrix.columns, reverse=True)
        )

        # Count observed and missing combinations
        total_combinations = len(df_heatmap)

        observed_combinations = int(
            (df_heatmap["sample_size"] > 0).sum()
        )

        missing_combinations = (
            total_combinations - observed_combinations
        )

        # Display matrix coverage
        coverage_col1, coverage_col2, coverage_col3 = st.columns(3)

        coverage_col1.metric(
            "Total Combinations",
            f"{total_combinations:,}"
        )

        coverage_col2.metric(
            "Combinations with Data",
            f"{observed_combinations:,}"
        )

        coverage_col3.metric(
            "Combinations without Data",
            f"{missing_combinations:,}"
        )

        # ====================================================
        # HEATMAP 1 - DECISION ADVANTAGE
        # ====================================================

        st.subheader("2. Decision Advantage Heatmap")

        st.markdown(
            """
            This heatmap displays the historical difference between
            the two conversion options:

            **Two-Point WP − Extra Point WP**

            - Negative values favor the Extra Point.
            - Positive values favor the Two-Point conversion.
            - Values between -0.005 and +0.005 are classified as Neutral.
            - X indicates that no historical observations are available.
            """
        )

        # Prepare the decision advantage values
        decision_values = decision_matrix.copy()

        # Mask combinations without historical observations
        decision_mask = decision_values.isna()

        # Determine a symmetric color scale around zero
        valid_decision_values = decision_values.stack()

        if valid_decision_values.empty:
            raise ValueError(
                "No valid Win Probability differences are available."
            )

        max_abs_difference = float(
            valid_decision_values.abs().max()
        )

        if max_abs_difference == 0:
            max_abs_difference = 0.005

        # Create the decision advantage heatmap
        fig1, ax1 = plt.subplots(figsize=(19, 9))

        decision_cmap = plt.get_cmap("RdBu_r").copy()
        decision_cmap.set_bad("#D9D9D9")

        decision_norm = TwoSlopeNorm(
            vmin=-max_abs_difference,
            vcenter=0,
            vmax=max_abs_difference
        )

        sns.heatmap(
            decision_values,
            mask=decision_mask,
            cmap=decision_cmap,
            norm=decision_norm,
            linewidths=0.15,
            linecolor="white",
            cbar_kws={
                "label": "Two-Point WP − Extra Point WP"
            },
            ax=ax1
        )

        # Mark combinations without historical observations
        missing_positions = np.where(decision_mask.to_numpy())

        for row_position, column_position in zip(
            missing_positions[0],
            missing_positions[1]
        ):
            ax1.text(
                column_position + 0.5,
                row_position + 0.5,
                "X",
                ha="center",
                va="center",
                fontsize=6,
                color="#555555"
            )

        # Configure the decision heatmap axes
        ax1.set_title(
            "Historical Decision Advantage by Score Difference and Time",
            fontsize=14,
            pad=16
        )

        ax1.set_xlabel(
            "Time Remaining in Regulation (Minutes)",
            fontsize=11
        )

        ax1.set_ylabel(
            "Scoring Team Score Difference Before Conversion",
            fontsize=11
        )

        # Display selected time labels
        time_positions = np.arange(
            0,
            len(decision_matrix.columns),
            5
        )

        # Include the final time bin in the x-axis labels
        last_position = len(decision_matrix.columns) - 1

        if last_position not in time_positions:
            time_positions = np.append(
                time_positions,
                last_position
            )

        time_labels = [
            str(int(decision_matrix.columns[position]) + 1)
            for position in time_positions
        ]

        ax1.set_xticks(time_positions + 0.5)
        ax1.set_xticklabels(
            time_labels,
            rotation=0
        )

        ax1.set_yticklabels(
            ax1.get_yticklabels(),
            rotation=0
        )

        # Add the missing observations legend
        neutral_legend = Patch(
            facecolor="#D9D9D9",
            edgecolor="white",
            label="X = No historical observations"
        )

        ax1.legend(
            handles=[neutral_legend],
            loc="upper left",
            bbox_to_anchor=(1.15, 1.02),
            frameon=False
        )

        fig1.tight_layout()

        st.pyplot(
            fig1,
            use_container_width=True
        )

        plt.close(fig1)

        st.caption(
            "Color intensity represents the magnitude of the historical "
            "Win Probability difference. The neutral classification "
            "threshold is ±0.005."
        )

        # ====================================================
        # HEATMAP 2 - HISTORICAL SAMPLE SUPPORT
        # ====================================================

        st.subheader("3. Historical Sample Support Heatmap")

        st.markdown(
            """
            This heatmap displays the number of historical observations
            supporting each score-time combination.

            A logarithmic color scale is used because the number of
            observations varies considerably across the matrix.

            - Higher values indicate more historical observations.
            - Lower values indicate fewer historical observations.
            - X indicates that no historical observations are available.
            """
        )

        # Prepare the sample support values
        sample_values = sample_matrix.astype(float)

        # Mask combinations without historical observations
        sample_mask = sample_values <= 0

        # Find the maximum historical sample size
        max_sample_size = float(
            sample_values.where(~sample_mask).max().max()
        )

        # Create the historical sample support heatmap
        fig2, ax2 = plt.subplots(figsize=(19, 9))

        sample_cmap = plt.get_cmap("YlGnBu").copy()
        sample_cmap.set_bad("#D9D9D9")

        sns.heatmap(
            sample_values,
            mask=sample_mask,
            cmap=sample_cmap,
            norm=LogNorm(
                vmin=1,
                vmax=max_sample_size
            ),
            linewidths=0.15,
            linecolor="white",
            cbar_kws={
                "label": "Number of Historical Observations",
                "ticks": [1, 2, 5, 10, 25, 50, 100, 200, 360]
            },
            ax=ax2
        )

        # Mark combinations without historical observations
        missing_sample_positions = np.where(
            sample_mask.to_numpy()
        )

        for row_position, column_position in zip(
            missing_sample_positions[0],
            missing_sample_positions[1]
        ):
            ax2.text(
                column_position + 0.5,
                row_position + 0.5,
                "X",
                ha="center",
                va="center",
                fontsize=6,
                color="#555555"
            )

        # Configure the sample support heatmap axes
        ax2.set_title(
            "Historical Sample Support by Score Difference and Time",
            fontsize=14,
            pad=16
        )

        ax2.set_xlabel(
            "Time Remaining in Regulation (Minutes)",
            fontsize=11
        )

        ax2.set_ylabel(
            "Scoring Team Score Difference Before Conversion",
            fontsize=11
        )

        # Display selected time labels
        sample_time_positions = np.arange(
            0,
            len(sample_matrix.columns),
            5
        )

        # Include the final time bin in the x-axis labels
        sample_last_position = len(sample_matrix.columns) - 1

        if sample_last_position not in sample_time_positions:
            sample_time_positions = np.append(
                sample_time_positions,
                sample_last_position
            )

        sample_time_labels = [
            str(int(sample_matrix.columns[position]) + 1)
            for position in sample_time_positions
        ]

        ax2.set_xticks(sample_time_positions + 0.5)
        ax2.set_xticklabels(
            sample_time_labels,
            rotation=0
        )

        ax2.set_yticklabels(
            ax2.get_yticklabels(),
            rotation=0
        )

        # Add the missing observations legend
        sample_legend = Patch(
            facecolor="#D9D9D9",
            edgecolor="white",
            label="X = No historical observations"
        )

        ax2.legend(
            handles=[sample_legend],
            loc="upper left",
            bbox_to_anchor=(1.15, 1.02),
            frameon=False
        )

        fig2.tight_layout()

        st.pyplot(
            fig2,
            use_container_width=True
        )

        plt.close(fig2)

        st.caption(
            "The logarithmic scale improves visibility across combinations "
            "with different sample sizes. Sample size represents historical "
            "observations, not statistical confidence."
        )

        # ====================================================
        # METHODOLOGY AND LIMITATIONS
        # ====================================================

        st.divider()

        with st.expander("Understanding the Historical Analysis"):

            st.markdown(
                """
                **Decision Advantage**

                The decision estimate is calculated as:

                Two-Point WP minus Extra Point WP.

                - Negative values favor the Extra Point.
                - Positive values favor the Two-Point conversion.
                - Differences between -0.005 and +0.005 are classified as Neutral.

                **Suggested Decision**

                The suggested decision identifies the option with the
                higher historical estimated Win Probability.

                It is a historical comparison, not a guarantee of the
                best decision in every individual game.

                **Historical Sample Support**

                Sample size indicates the number of historical observations
                available for a score-time combination.

                It is not a statistical confidence interval and does not
                measure statistical uncertainty.

                **Important Limitations**

                - Estimates are based on historical observations.
                - Historical associations do not establish causal effects.
                - More observations do not automatically guarantee
                  more accurate estimates.
                - The recommendation is not a guarantee of the outcome.
                - Overtime situations are not included in this version.
                """
            )

    except Exception as error:
        # Display errors related to loading or plotting the heatmaps
        st.error(
            f"An error occurred while generating the historical heatmaps: {error}"
        )


# ============================================================
# TAB 3 - ABOUT THE PROJECT
# ============================================================

with tab_about:

    st.subheader("About The 2-Point Decision")

    st.markdown(
        """
        **The 2-Point Decision** is a college football decision-support
        project that explores post-touchdown conversion choices.

        The application compares historical Win Probability (WP)
        estimates for two options:

        - **Extra Point:** attempt the one-point conversion.
        - **Two-Point Conversion:** attempt the two-point conversion.
        """
    )

    st.divider()

    st.subheader("Project Overview")

    overview_col1, overview_col2, overview_col3 = st.columns(3)

    overview_col1.metric("Seasons Analyzed", "2021–2025")
    overview_col2.metric("Score-Time Combinations", "1,980")
    overview_col3.metric("Combinations with Data", "1,604")

    st.markdown(
        """
        The historical decision matrix organizes game situations by
        the scoring team's score difference before the conversion and
        the time remaining in regulation.

        The matrix contains 33 score-difference values (from -16 to +16)
        and 60 one-minute time intervals. Some combinations have no
        historical observations; these are identified explicitly rather
        than being treated as zero or estimated values.
        """
    )

    st.divider()

    st.subheader("Methodology")

    st.markdown(
        """
        **Win Probability Difference**

        The comparison is calculated as:

        `Two-Point WP − Extra Point WP`

        - A negative difference favors the Extra Point.
        - A positive difference favors the Two-Point conversion.
        - Differences between -0.005 and +0.005 are classified as Neutral.

        **Historical Sample Support**

        The number of observations is displayed alongside the estimated
        Win Probabilities. It indicates how many historical records
        contribute to a score-time combination.

        Sample size is not a confidence interval and does not measure
        statistical uncertainty.
        """
    )

    st.warning(
        "This application presents historical estimates, not causal "
        "effects or guaranteed outcomes. The suggested decision should "
        "be interpreted alongside the available sample support and "
        "the context of the individual game."
    )

    st.divider()

    st.subheader("Data and Technology")

    st.markdown(
        """
        **Data scope:** College football historical Win Probability data
        from the 2021–2025 seasons.

        **Technologies used in the project:**
        - Python
        - Pandas and Polars
        - Streamlit
        - Matplotlib and Seaborn

        The application is built to make the historical analysis
        interactive and easier to explore.
        """
    )

    st.divider()

    st.subheader("Author")

    st.markdown(
        """
        ### Gustavo Freitas

        Statistics | Data Analytics | Sports Analytics

        This project was independently developed as an application
        of statistical analysis and data analytics to college football.
        """
    )

    author_col1, author_col2 = st.columns(2)

    with author_col1:
        st.link_button(
            "GitHub Profile",
            "https://github.com/gustavocpfreitass",
            use_container_width=True
        )

    with author_col2:
        st.link_button(
            "LinkedIn Profile",
            "https://www.linkedin.com/in/gustavo-campos-pereira-freitas/",
            use_container_width=True
        )


# ============================================================
# APPLICATION FOOTER
# ============================================================

st.divider()

st.markdown(
    """
    <div style="text-align: center; color: #808495; font-size: 0.85rem;">
        <strong>The 2-Point Decision</strong> · Historical Win Probability Analysis<br>
        Created &amp; Developed by <strong>Gustavo Freitas</strong><br>
        <a href="https://github.com/gustavocpfreitass" target="_blank">GitHub</a>
        &nbsp;·&nbsp;
        <a href="https://www.linkedin.com/in/gustavo-campos-pereira-freitas/" target="_blank">LinkedIn</a>
    </div>
    """,
    unsafe_allow_html=True
)
