"""Tables and numbers printed by the executed notebook (copied verbatim, cell numbers in comments)."""
T = {}
T["hypothesis"] = {"head": ["Test", "Statistic", "p-value", "Detail", "Decision (α=0.05)"], "rows": [  # cell 82
    ["Z-test, weekday vs weekend (2023)", 2.352, 0.0187, "diff 3.92 GW", "Reject H0"],
    ["Paired t-test, May 2023 vs May 2022", -0.219, 0.828, "diff -0.58 GW", "Fail to reject"],
    ["Welch t-test, Jan 2024 vs Jan 2023", 9.128, "<0.001", "diff 10.62 GW", "Reject H0"],
    ["Chi-square, region × shortage day", 3617.18, "<0.001", "dof 4", "Reject H0"],
    ["One-way ANOVA, demand across 4 seasons (2023)", 109.39, "<0.001", "4 groups", "Reject H0"],
    ["Kruskal-Wallis (non-parametric check)", 186.29, "<0.001", "4 groups", "Reject H0"]]}
T["tukey"] = {"head": ["Group 1", "Group 2", "Mean diff (GW)", "p-adj", "Lower", "Upper", "Significant"], "rows": [  # cell 83
    ["M", "PM", -18.78, "<0.001", -23.08, -14.47, "Yes"], ["M", "S", -16.65, "<0.001", -20.44, -12.86, "Yes"],
    ["M", "W", -25.17, "<0.001", -28.98, -21.35, "Yes"], ["PM", "S", 2.12, 0.621, -2.41, 6.65, "No"],
    ["PM", "W", -6.39, 0.002, -10.94, -1.84, "Yes"], ["S", "W", -8.51, "<0.001", -12.58, -4.44, "Yes"]],
    "note": "W winter, S summer, M monsoon, PM post-monsoon."}
T["power"] = {"head": ["Shift (GW) \\ days per group", "5", "10", "20", "40", "80"], "rows": [  # cell 85
    ["0 (Type I error rate)", .048, .042, .042, .054, .050], ["2", .038, .064, .064, .098, .122], ["5", .058, .104, .172, .320, .592],
    ["10", .138, .302, .548, .836, .988], ["15", .280, .596, .898, .998, 1.0]]}
T["bias_variance"] = {"head": ["Tree depth", "Train MAE", "Validation MAE", "CV MAE", "CV std"], "rows": [  # cell 88 (MW)
    [2, 6355, 12412, 8462, 2177], [4, 4168, 7010, 5079, 811], [6, 3389, 5409, 4280, 413], [8, 2967, 5171, 4254, 179], [10, 2579, 5016, 4593, 94],
    [12, 2121, 5226, 4787, 170], [15, 1415, 5521, 5146, 162], [18, 818, 5603, 5209, 255], [22, 342, 5423, 5257, 210], [26, 117, 5694, 5408, 169], ["unlimited", 0, 5563, 5352, 178]]}
T["retrain"] = {"head": ["Quarter starting", "Static model MAPE %", "Retrained MAPE %"], "rows": [  # cell 108
    ["2023-01-01", 1.711, 1.711], ["2023-04-01", 2.720, 3.076], ["2023-07-01", 3.382, 3.167], ["2023-10-01", 3.308, 2.373], ["2024-01-01", 3.808, 1.508], ["2024-04-01", 4.228, 3.406]]}
T["drift"] = {"head": ["Feature", "PSI", "Status"], "rows": [  # cell 106; <0.1 stable, 0.1-0.25 moderate, >0.25 high
    ["lag_24", 1.556, "High drift"], ["roll168_mean", 6.271, "High drift"], ["NR_lag24", 0.217, "Moderate"], ["SR_lag24", 1.914, "High drift"], ["hour_sin", 0.0, "Stable"]]}
T["api"] = {"head": ["Request", "HTTP status"], "rows": [["GET /health", 200], ["GET /model-card", 200], ["POST /predict (valid)", 200],  # cell 104
    ["POST /predict (missing feature)", 422], ["POST /predict (negative lag)", 422]]}
T["model_card"] = {"head": ["Field", "Value"], "rows": [["Version", "v1.0.0"], ["Algorithm", "Linear regression"], ["Training rows", "40,560"],  # cell 102
    ["Artefact size", "3 kB"], ["Artefact SHA-256 (prefix)", "64adf6cce12f59f0"], ["scikit-learn", "1.9.1"]]}
T["summary"] = {"head": ["Item", "Value"], "rows": [["Records analysed", "223,462"], ["Columns", 469], ["Best regression model", "Linear regression"],  # cell 112
    ["Test MAPE %", 2.21], ["Test MAE (MW)", 3891], ["Seasonal-naive MAPE %", 4.35], ["Best peak classifier", "Logistic regression"],
    ["K-Means k / silhouette", "3 / 0.27"], ["PCA components for 90% variance", 24]]}
T["split"] = {"head": ["Set", "Rows", "Start", "End"], "rows": [["Train", "34,728", "2019-01-15", "2022-12-31"], ["Validation", "5,832", "2023-01-01", "2023-08-31"], ["Test", "5,832", "2023-09-01", "2024-04-30"]]}  # cell 47
T["regression_base"] = {"head": ["Model", "MAE (MW)", "RMSE (MW)", "MAPE %", "R²"], "rows": [  # cell 50
    ["Seasonal naive (lag 168)", 8827.6, 11392.0, 4.921, .630], ["Linear regression", 4044.7, 5419.5, 2.265, .916], ["Ridge (α=10)", 4045.5, 5420.4, 2.265, .916],
    ["KNN (k=15)", 6676.4, 8650.0, 3.608, .786], ["Decision tree (depth 12)", 5049.7, 6978.6, 2.741, .861]]}
T["classification_report"] = {"head": ["Class", "Precision", "Recall", "F1", "Support"], "rows": [["Normal", .98, .97, .97, 4860], ["Peak", .84, .88, .86, 972],  # cell 90 (logistic regression)
    ["Accuracy", "", "", .95, 5832]]}
T["lime"] = {"head": ["Rule", "Weight (MW)"], "rows": [["lag_24 > 0.71", 21103.7], ["year > 1.33", 12203.8], ["lag_48 > 0.70", 5899.0], ["lag_72 > 0.68", 2330.7],  # cell 78
    ["lag_168 > 0.70", 1778.7], ["-0.63 < weekend <= 1.58", -955.7], ["dow_sin <= -1.11", -712.8], ["same_hour_week_mean > 0.70", 608.4]]}
T["random_search"] = {"head": ["Learning rate", "Max leaf nodes", "Iterations", "CV MAE (MW)"], "rows": [  # cell 69, top 8
    [.034, 78, 254, 3922.8], [.021, 73, 674, 3986.9], [.034, 54, 389, 4017.8], [.042, 38, 252, 4090.7], [.031, 38, 530, 4144.5], [.047, 68, 589, 4178.2], [.128, 74, 566, 4232.6], [.276, 58, 417, 4235.7]]}
T["twh"] = {"head": ["Year", "ER", "NER", "NR", "SR", "WR", "National table", "Sum of states"], "rows": [  # cell 30 (TWh)
    [2019, 144.2, 16.1, 379.0, 333.4, 389.0, 1260.4, 1261.6], [2020, 123.8, 14.2, 332.5, 288.9, 344.1, 1103.4, 1103.5], [2021, 158.9, 17.6, 402.1, 346.9, 435.0, 1360.4, 1360.5],
    [2022, 171.5, 18.3, 440.1, 357.3, 465.9, 1453.0, 1453.0], [2023, 185.1, 19.6, 466.1, 412.1, 507.6, 1590.5, 1590.4], [2024, 196.3, 20.5, 515.8, 423.5, 529.1, 1685.1, 1685.1],
    [2025, 200.6, 21.5, 506.7, 428.7, 540.5, 1698.1, 1698.0], [2026, 194.1, 20.0, 485.0, 429.6, 516.2, 1645.0, 1644.9]]}
T["region_load"] = {"head": ["Region", "Mean (GW)", "Load factor"], "rows": [["WR", 50.4, .69], ["ER", 18.6, .64], ["SR", 41.6, .61], ["NR", 47.9, .59], ["NER", 2.0, .56]]}  # cell 23
T["facts"] = {  # cells 14, 16, 21, 25, 26, 32, 40
    "clt": "Standard error for n=30: theory 4,218 MW, simulation 4,336 MW.",
    "dist": ["Normal fit, January 11:00 demand: mean 179.2 GW, SD 21.0 GW (Shapiro-Wilk p = 1.7e-7, so not exactly normal).",
             "High-demand hours per day: observed variance 25.1 against 2.16 for a Binomial(24, 0.10). Hot days cluster high hours together, so hours are not independent.",
             "Low-frequency blocks per day: Poisson λ = 5.38 but observed variance 39.7, so counts are over-dispersed."],
    "numpy": ["Vectorised share calculation: 0.6 ms against 140 ms for the Python loop (233 times faster).",
              "Regional share of national demand: NR 29.9%, WR 31.4%, ER 11.6%, SR 25.9%, NER 1.3%.",
              "OLS on sine/cosine time features and trend: R² = 0.584."],
    "cleaning": ["No duplicate timestamps, state-days, SCADA slots or daily dates.", "No missing hours in the hourly file; 69 daily dates and 70 state dates are missing at source.",
                 "Missing values in the state table are rare (at most 131 cells in any column) and are dropped by the rule-based cleaning."],
    "features": "46,392 hourly rows with 27 features: hour, weekday, month, day of year, year, weekend flag, sine/cosine of hour, weekday and day of year, demand lags (24, 48, 72, 168, 336 h), rolling 24 h and 168 h mean and SD, same-hour-last-weeks mean, regional lag-24 demand, and a season label.",
    "insights": ["Demand grew about 5.3% per year between 2019 and 2023; mean hourly national demand was 160 GW.",
                 "The daily peak occurs around hour 11 and the trough around hour 3; April to June hours carry a higher risk of extreme demand (P(High|Summer)=0.13 vs 0.10 overall).",
                 "Solar supplied 10.0% of 15-minute generation since Nov 2024, creating an evening net-demand ramp of up to 13.8 GW per hour.",
                 "The best day-ahead model (Linear regression) achieves a held-out MAPE of 2.21% against 4.35% for a seasonal-naive baseline.",
                 "State shortages are rare (3.4% of test state-days); resampling raises recall from 0.08 to 0.54."],
    "next_day": "Next-day forecast for 2024-05-01: lowest around 03:00 (183.6 GW), highest around 11:00 (213.3 GW).",
}

# Hypothesis tests in full (notebook section 5.1 and 1.4). Numbers are the notebook's printed results.
# Test = day-level mean national demand in GW unless stated. alpha = 0.05 throughout.
T["hyp"] = [
 {"name": "Weekday vs weekend demand", "q": "Do weekdays use more electricity than weekends?",
  "h0": "μ<sub>weekday</sub> = μ<sub>weekend</sub> (mean daily demand is the same)", "h1": "μ<sub>weekday</sub> ≠ μ<sub>weekend</sub> (two-sided)",
  "test": "Two-sample Z-test", "why": "Compares two group means; about 260 weekdays and 105 weekend days in 2023, so the normal approximation holds.",
  "res": "z = 2.352, p = 0.0187, difference 3.92 GW", "reject": True,
  "meaning": "Weekdays draw about 3.9 GW more than weekends. The difference is unlikely to be chance."},
 {"name": "May 2023 vs May 2022", "q": "Did May demand change between the two years?",
  "h0": "μ<sub>d</sub> = 0 (mean paired daily difference, 2023 minus 2022, is zero)", "h1": "μ<sub>d</sub> ≠ 0",
  "test": "Paired t-test", "why": "Days are matched one to one across the two Mays, so the test works on the differences.",
  "res": "t = −0.219, p = 0.828, difference −0.58 GW", "reject": False,
  "meaning": "No evidence that May demand changed. A 0.6 GW gap is well within normal day-to-day variation."},
 {"name": "January 2024 vs January 2023", "q": "Was demand higher in January 2024 than a year earlier?",
  "h0": "μ<sub>Jan 2024</sub> = μ<sub>Jan 2023</sub>", "h1": "μ<sub>Jan 2024</sub> ≠ μ<sub>Jan 2023</sub>",
  "test": "Welch two-sample t-test", "why": "Compares two independent months without assuming equal variances.",
  "res": "t = 9.128, p < 0.001, difference 10.62 GW", "reject": True,
  "meaning": "January 2024 demand was about 10.6 GW higher. This is a real increase, consistent with the 5% yearly growth."},
 {"name": "Region and shortage days", "q": "Is a shortage day (above 0.5 MU) equally likely in every region?",
  "h0": "Shortage occurrence is independent of region", "h1": "Shortage occurrence depends on region",
  "test": "Chi-square test of independence", "why": "Both variables are categorical: region (5 levels) and shortage day (yes or no).",
  "res": "χ² = 3617.18, dof = 4, p < 0.001", "reject": True,
  "meaning": "Shortage risk differs by region: about 15% of Northern state-days against 1.5% in the South."},
 {"name": "Demand across four seasons (2023)", "q": "Does mean demand differ between winter, summer, monsoon and post-monsoon?",
  "h0": "μ<sub>winter</sub> = μ<sub>summer</sub> = μ<sub>monsoon</sub> = μ<sub>post-monsoon</sub>", "h1": "At least one season has a different mean",
  "test": "One-way ANOVA, then Tukey HSD", "why": "Compares more than two group means at once; Tukey shows which pairs differ.",
  "res": "F = 109.39, p < 0.001", "reject": True,
  "meaning": "Seasons differ clearly. Tukey shows every pair differs except summer and post-monsoon."},
 {"name": "Seasons without assuming normality", "q": "Does the seasonal difference hold without distribution assumptions?",
  "h0": "All four seasons have the same distribution of daily demand", "h1": "At least one season's distribution differs",
  "test": "Kruskal-Wallis test", "why": "Rank-based alternative to ANOVA, used as a robustness check.",
  "res": "H = 186.29, p < 0.001", "reject": True,
  "meaning": "Same conclusion as ANOVA, so the result does not depend on the normality assumption."},
 {"name": "Is demand normally distributed?", "q": "Is January 11:00 demand normally distributed?",
  "h0": "The data come from a normal distribution", "h1": "The data do not come from a normal distribution",
  "test": "Shapiro-Wilk test", "why": "Checks the normality assumption behind the Normal fit in the distributions section.",
  "res": "p = 1.7 × 10<sup>−7</sup> (all January 11:00 readings)", "reject": True,
  "meaning": "Demand is not exactly normal, so the Normal curve is only an approximation."},
]
T["terms"] = {"head": ["Term", "Meaning", "How it is used here"], "rows": [
 ["Null hypothesis (H0)", "The default claim of no difference or no effect.", "Every test starts by assuming H0 is true."],
 ["Alternative hypothesis (H1)", "The claim that there is a difference or an effect.", "Accepted only if the data contradict H0 strongly enough."],
 ["Significance level (α)", "The false-alarm rate we tolerate.", "α = 0.05 for every test."],
 ["p-value", "Chance of data at least this extreme if H0 were true.", "If p < 0.05, reject H0."],
 ["Type I error", "Rejecting H0 when it is true (false positive).", "Probability equals α; simulated at about 5%."],
 ["Type II error (β)", "Failing to reject H0 when H1 is true (missed effect).", "Falls as sample size and effect size grow."],
 ["Power (1 − β)", "Chance of detecting a real effect.", "Shown in the power table below."]]}
