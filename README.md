# 🏈 The 2-Point Decision

### College Football Decision Support Tool

An interactive data analytics application designed to explore post-touchdown conversion decisions in college football using historical Win Probability (WP) estimates.

The project compares the estimated Win Probability of attempting an Extra Point (1-point conversion) versus a Two-Point Conversion (2-point conversion) across different game situations.

---

## 🎯 Project Objective

In American football, teams must decide whether to attempt an Extra Point or a Two-Point Conversion after scoring a touchdown.

This project explores how that decision relates to the game situation, considering:

- Score difference.
- Time remaining in the game.
- Historical Win Probability estimates.
- Number of historical observations available for each situation.

The goal is to provide an interactive historical reference to support this decision.

## 📊 Data Overview

- **Seasons:** 2021–2025
- **Competition:** NCAA Division I FBS College Football
- **Data source:** Historical ESPN Play-by-Play and Win Probability data.
- **Final analytical dataset:** 19,609 regulation observations.
- **Score-time combinations:** 1,980.
- **Combinations with historical observations:** 1,604.

The decision matrix contains 33 score-difference values (from -16 to +16) and 60 one-minute time intervals.

Game situations without historical observations are explicitly identified rather than treated as zero or estimated values.

## 🧠 Methodology

The main comparison is calculated as:

**Win Probability Difference = Two-Point WP − Extra Point WP**

The decision classification follows these thresholds:

| Win Probability Difference | Historical Classification |
|---|---|
| Below -0.005 | Extra Point Advantage |
| Between -0.005 and +0.005 | Neutral |
| Above +0.005 | Two-Point Advantage |

The application also displays the historical sample size associated with each score-time combination.

### Statistical Considerations

Sample size represents the number of historical observations available for a specific game situation. It is not a confidence interval or a direct measure of statistical uncertainty.

The results represent historical comparisons of estimated Win Probability values. They should not be interpreted as causal effects or guarantees of future outcomes.

## 🖥️ Application Features

### 1. Decision Analysis

Enter a game situation, including the scoreboard, scoring team, quarter, and remaining time.

The application retrieves the corresponding historical estimates and compares the two conversion options.

### 2. Historical Heatmaps

Explore the historical decision matrix through two visualizations:

- **Decision Advantage Heatmap:** displays the Win Probability difference across score and time combinations.
- **Historical Sample Support Heatmap:** displays the number of observations available for each combination.

### 3. About the Project

Explore the project's objectives, methodology, data scope, technologies, and author information.

## 🛠️ Technologies

- Python
- Pandas
- Polars
- NumPy
- Streamlit
- Matplotlib
- Seaborn
- Parquet

## 🚀 Running the Application Locally

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd The_2_Point_Decision_App
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the Streamlit application:

```bash
python -m streamlit run app/main.py
```

## ⚠️ Limitations and Future Improvements

This version focuses on historical Win Probability comparisons based on score difference and time remaining.

It does not currently incorporate additional game-specific variables such as team strength, offensive or defensive performance, injuries, weather conditions, or tactical context.

Potential future developments include:

- Statistical uncertainty estimation using game-level cluster bootstrap.
- Confidence intervals for historical Win Probability differences.
- Additional contextual variables.
- Expanded historical coverage.
- Further model validation and evaluation.

## 👨‍💻 Author

**Gustavo Freitas**

Statistics | Data Analytics | Sports Analytics

- [GitHub](https://github.com/gustavocpfreitass)
- [LinkedIn](https://www.linkedin.com/in/gustavo-campos-pereira-freitas/)

---

*The 2-Point Decision — Exploring the numbers behind one of football's most interesting decisions.*