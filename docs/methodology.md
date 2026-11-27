# Methodology

The project has four analyses, each in its own script. Each one tests an assumption the
previous one relied on.

1. **Linear regression** — do shopper characteristics predict spending?
2. **Descriptive and machine-learning analysis** — what is bought, how large is the
   intention–action gap, and can healthy purchasing be predicted from individual traits?
3. **Own survey** — does an independent local sample point to the same barriers?
4. **Monte Carlo scenario analysis** — what could a school program achieve under
   literature-based assumptions?

## 1. Linear regression (`act1_linear_regression.py`)

- **Data:** `shopper_clean_v2.csv` (n = 1,135).
- **Outcome:** `total_spent_numeric` (spend per visit, MXN).
- **Predictors:** `age_group`, `sex`, `purchase_frequency` (one-hot) and `household_size`,
  `monthly_food_budget`, `purchase_freq_monthly` (numeric).
- **Model:** linear regression with 5-fold cross-validation; a `statsmodels` OLS summary is
  also written.
- **Result:** mean CV R² = 0.032. Demographics and budget explain almost none of the
  variation in spending.

## 2. Descriptive and machine-learning analysis (`act2_ml_insights.py`)

- **Data:** shopper, shopkeeper and last-mile files.
- **Product classification** (structured `products_purchased` field; the free-text field
  `healthy_products_bought` was too noisy to use):
  - unhealthy: sugary drinks, salty snacks, bakery items, cigarettes;
  - healthy: fruit and vegetables, bottled water;
  - neutral: bread/tortillas, dairy.
- **Intention–action gap:** agreement with `daily_unhealthy_affects_health`,
  `would_choose_healthier`, `recommend_more_healthy` and `healthy_price_perception`,
  compared with whether a healthy product was bought on the surveyed visit. All measures
  come from the same 1,135 respondents, but intent is general while purchase refers to a
  single visit.
- **Classifier:** random forest (400 trees, balanced class weights) predicting a healthy
  purchase; ROC-AUC from 5-fold CV; permutation importance on a stratified hold-out set.
- **Supply side:** share of last-mile deliveries that offered healthy products
  (`offered_healthy`) and share of shopkeepers who stock them (`offers_healthy`).

## 3. Own survey (`act3_own_survey.py`)

- **Data:** `own_survey_104.csv` (98 rows; San Luis Potosí; Dec 2025 – Jan 2026;
  `;`-delimited).
- **Analysis:** text normalisation, frequency counts (including multi-response items),
  parental status by level of concern, and most-requested solutions.
- **Sample:** non-probability and regional. About 63% of respondents are aged 18–30, 37%
  are students and 29% are parents. The survey is used for triangulation and hypothesis
  generation, not for population estimates.

## 4. Monte Carlo scenario analysis (`act4_montecarlo_v2.py`)

The simulation projects adolescent obesity prevalence over five years under a three-year
school program. It propagates parameter uncertainty; it is a scenario analysis, not a
forecast.

- **Population.** Age-standardised BMI z-score, z ~ N(μ, σ), calibrated so that 41.1% have
  z > +1 and 17.2% have z > +2 (ENSANUT 2020–2022, ages 12–19), giving μ = 0.688,
  σ = 1.386. Working on the z scale keeps the WHO cut-offs fixed as the cohort ages.
  Prevalence is computed analytically, so there is no finite-cohort noise.
- **Secular trend.** τ ~ N(0.01, 0.005) z units per year (assumption), applied to all
  scenarios.
- **Effect.** Diet + activity interventions in adolescents aged 12–18, medium-term zBMI
  mean difference −0.05 (95% CI −0.10 to 0.01; Spiga et al. 2024, Cochrane CD015330),
  modelled as E ~ N(−0.05, 0.028) with SD = (UB − LB)/3.92. zBMI is the model's own scale,
  so no conversion is needed. Meta-analytic estimates are treated as total effects, not
  annual increments. Post-program retention of 0.4 is the ratio of the long-term (−0.02) to
  the medium-term estimate in the same review.
- **Scenarios** (all active scenarios except the null share the same effect distribution):

  | Scenario | Adherence | Accrual during program | Retention per year after program |
  |---|---|---|---|
  | No intervention | — | — | — |
  | Null (Brown et al. 2019, ages 13–18: N(0.01, 0.031)) | 1.0 | once | 1.0 |
  | Conservative | 0.6 | once | 0 |
  | Central | 0.8 | once | 0.4 |
  | Optimistic | 1.0 | every program year | 1.0 |

- **Uncertainty.** 5,000 runs per scenario with common random numbers (one effect quantile
  and one trend path per run, shared across scenarios). Reported: mean prevalence, median
  difference from no intervention, and 2.5th–97.5th percentiles (95% UI).
- **Sensitivity.** One-way analysis of adherence, post-program retention, program
  duration, effect quantile and accrual rule.
- **Cost.** MXN 47 per student per year over three years, divided by the median reduction.

### Changes from v1 (`act4_montecarlo_intervention.py`)

v1 added the effect every simulated year, counting a roughly one-year total effect five
times, and used fixed age-12 BMI cut-offs while BMI grew with age, which raised
no-intervention obesity from about 15% to 31.9% by year 5. Its main effect input
(−0.17 kg/m²) could not be found in the cited Cochrane review. v2 corrects these points,
takes its inputs from the adolescent Cochrane review and adds uncertainty intervals. See `montecarlo_v2_paper_text.md` for a full comparison.

## Reproducibility

- Each script is independent, reads from `data/` and writes to `results/`.
- Seeds are fixed (`random_seed = 42` in the parameter files).
- Dependencies are listed in `requirements.txt`.

## Ethics

- MIT LiftLab data and the team survey are anonymised.
- Five respondents to the team survey reported being under 18; the consent procedure
  used for them should be documented.
- The school program is a proposal; any pilot requires ethical review.
