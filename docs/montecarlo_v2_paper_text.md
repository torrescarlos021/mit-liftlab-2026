# Monte Carlo v2 — revision notes and manuscript text

Generated with `python src/act4_montecarlo_v2.py` (5,000 runs, seed 42).
Parameters: `data/montecarlo_v2_parameters.json`.

## 1. What the v1 code actually did

The model described in the manuscript draft (Eq. 5, components A–D with effects in
percentage points, Table 4) is not implemented in the code. `act4_montecarlo_intervention.py`
simulates the BMI of a 1,000-student cohort with a single combined effect (−0.17 kg/m²).
Answers to the open notes in the draft:

| Note | Answer |
|---|---|
| (i) Is ΔO annual or one-time? | Annual and cumulative: `cur = cur + g + eff` runs every year, so a roughly one-year total effect is counted five times (−0.17 × 0.8 × 5 = −0.68 kg/m²). |
| (ii) Why does "no intervention" equal 31.9%? | 31.9% is not a baseline; it is year-5 obesity without intervention. At year 0 the cohort is at ~15%. It rises because the obesity cut-off stays at 26.0 (age 12) while BMI grows 0.45 kg/m² per year, an artefact of not using age-specific cut-offs. |
| (iii) How does "Conservative" give −2.1 pp? | It is not "50% efficacy": it is the upper CI bound (−0.06 kg/m²) × adherence 0.8, accumulated over five years. "Optimistic" uses the lower bound (−0.29). That the −5.7 pp central result equals 1.2 + 1.8 + 0.9 + 1.8 is a coincidence. |
| (iv) 62% of variance due to B and D? | Not produced by the code, which has no separate components. The claim should be removed. |
| (v) Source of 31.9% | None; see (ii). ENSANUT 2020–2022 reports 17.2% obesity among adolescents aged 12–19. |
| "Program fails +0.1" | The `null_robustness` scenario; the code gives 31.87 vs. 31.87, a difference of ≈ 0. |

## 2. Source verification (2026-11-26)

| v1 input | Cited as | Finding |
|---|---|---|
| −0.17 kg/m² (−0.29, −0.06), "PA + nutrition" | Cochrane, NCBI Bookshelf | Not found in Brown et al. 2019 (CD001871). That review reports, for diet + physical activity: ages 6–12, zBMI −0.05 (−0.10, −0.01); ages 13–18, BMI −0.02 kg/m² (−0.10, 0.05) and zBMI 0.01 (−0.05, 0.07). |
| −0.33 kg/m² (−0.55, −0.11) | Silveira 2013 | Exists: *Preventive Medicine* 56(3–4):237–243. Nutrition education only, mixed ages. The .bib entry pointed to a different paper. Not used in v2. |
| zBMI −0.06 (−0.10, −0.03), adolescents | Brown 2020, *BMC Public Health* | No matching paper found. Removed. |
| 0.00 (−0.05, 0.04), long-term null | Hodder 2021, *Nutrients* | The figures belong to Cerrato-Carretero et al. 2021, *Healthcare* 9(4):396, ages 6–12, and are a standardised mean difference, not kg/m². Not used in v2. |

The Cochrane review was updated by age group in 2024. For the target age, the current
evidence is Spiga et al. 2024 (CD015330, ages 12–18), diet + activity vs control:

| Follow-up | BMI MD (kg/m²) | zBMI MD |
|---|---|---|
| Short (12 wk – <9 mo) | 0.03 (−0.07, 0.13); 11 studies; high certainty | −0.09 (−0.20, 0.02); 3 studies; very low |
| Medium (9 – <15 mo) | 0.01 (−0.09, 0.11); 8 studies; moderate | −0.05 (−0.10, 0.01); 6 studies; low |
| Long (≥15 mo) | 0.06 (−0.04, 0.16); 6 studies; moderate | −0.02 (−0.05, 0.01); 7 studies; low |

v2 uses the medium-term zBMI estimate as the program effect, the long-term/medium-term
ratio (0.4) as post-program retention, and the Brown 2019 adolescent estimate as the null
scenario. Because zBMI is the scale the model works on, no unit conversion is needed.

## 3. What changes in v2

1. Effects are treated as total effects reached during the program, not annual increments.
2. The population is modelled on the age-standardised BMI z-score, calibrated to ENSANUT 2020–2022 (41.1% overweight + obesity, 17.2% obesity), so WHO cut-offs do not move with age.
3. Effect inputs come from the adolescent Cochrane review (Spiga et al. 2024).
4. Medians and 95% uncertainty intervals of the difference from no intervention are reported, using common random numbers, with a one-way sensitivity analysis.

Key result: the central scenario gives −0.74 pp at year 3 (end of program; 95% UI −1.54 to
+0.07) and −0.12 pp at year 5. Every interval includes zero, which reflects the
adolescent evidence.

---

## 4. Replacement text for the manuscript

### 3.8 School program and Monte Carlo simulation (replace from "Youth obesity prevalence O(t)…" through Table 4)

We projected the effect of the program on adolescent obesity with a Monte Carlo scenario
analysis. Because BMI rises with age, the population is modelled on the age-standardised BMI
z-score (zBMI), for which the WHO cut-offs (z > +1 overweight, z > +2 obesity) do not change
with age. The baseline distribution was assumed normal, z ~ N(μ, σ), and calibrated so that
41.1% of adolescents are above +1 and 17.2% above +2, matching the 2020–2022 national survey
for ages 12–19 (Shamah-Levy et al., 2023); this gives μ = 0.688 and σ = 1.386. In year *t*,
prevalence is

$$O(t) = 1 - \Phi\!\left(\frac{2 - \mu - \sum_{s\le t}\tau_s - \Delta z(t)}{\sigma}\right), \qquad (5)$$

where τ_s ~ N(0.01, 0.005) is a secular trend in mean zBMI (an assumption applied
identically to all scenarios) and Δz(t) is the program effect. The effect was taken from
the Cochrane review of obesity prevention in adolescents aged 12–18 (Spiga et al., 2024):
for combined diet and activity interventions, the medium-term (9 to <15 months) zBMI mean
difference was −0.05 (95% CI −0.10 to 0.01; 6 studies, low certainty), which we model as
E ~ N(−0.05, 0.028), with the standard deviation derived from the CI as (UB − LB)/3.92.
Because this is a total effect at follow-up, the base model applies E once, scaled by
adherence, and holds it for the three program years. After the program ends the effect
decays by a retention factor per year; the central value of 0.4 is the ratio of the
long-term (≥ 15 months; −0.02) to the medium-term estimate in the same review. A null
scenario uses the adolescent estimate from the earlier version of the review, zBMI 0.01
(95% CI −0.05 to 0.07; Brown et al., 2019). Table 4 lists the scenarios. In each of 5,000
iterations the model draws one effect quantile and one trend path, shared by all scenarios
(common random numbers), so that differences between scenarios reflect assumptions rather
than simulation noise. We report the mean prevalence, the median difference from no
intervention and its 2.5th–97.5th percentile interval (95% uncertainty interval, UI). A
one-way sensitivity analysis moves each assumption between plausible bounds while holding
the others at central values. The simulation answers the question "what would happen if
the program performed like comparable interventions in the literature?", not "what will
the program achieve?".

**Table 4: Scenario definitions.**

| Scenario | Effect (zBMI) | Adherence | Accrual during 3 program years | Retention per year after program |
|---|---|---|---|---|
| No intervention | — | — | — | — |
| Null | N(0.01, 0.031); Brown et al. 2019, ages 13–18 | 1.0 | Once | 1.0 |
| Conservative | N(−0.05, 0.028); Spiga et al. 2024, medium term | 0.6 | Once | 0 (effect ends with program) |
| Central | N(−0.05, 0.028) | 0.8 | Once | 0.4 |
| Optimistic | N(−0.05, 0.028) | 1.0 | Added every program year (3×) | 1.0 (fully sustained) |

### 4.7 Monte Carlo projections (RQ4) (replace text and Table 9)

Table 9 and Figure 6 report the scenarios at the end of the program (year 3) and two years
later (year 5). In the central scenario, obesity prevalence at year 3 was 0.74 pp lower than
with no intervention (95% UI −1.54 to +0.07), equivalent to about 740 cases averted per
100,000 students; by year 5, as the effect decays, the difference fell to 0.12 pp
(−0.26 to +0.01). The conservative scenario gave a 0.56 pp reduction at year 3 and none at
year 5. Only under the optimistic assumption that the effect is gained anew each program
year and fully sustained did the reduction approach 3 pp (year 5: 2.73 pp; 95% UI −5.41 to
+0.27). Under the null scenario the difference was centred near zero (+0.19 pp; −0.95 to
+1.36). All uncertainty intervals include zero, reflecting the low-certainty adolescent
evidence on which the inputs rest. The one-way sensitivity analysis (Figure 8) shows that
the result depends most on whether the effect persists after the program (retention 0 to 1:
0 to 0.75 pp at year 5), followed by the uncertainty in the meta-analytic effect (0 to
0.25 pp) and whether it accumulates across program years (0.12 vs. 0.36 pp). Monte Carlo
standard errors of the mean differences were at most 0.02 pp.

**Table 9: Adolescent obesity prevalence (zBMI > +2) by scenario. 5,000 runs; baseline 17.2%.**

| Scenario | Year 3: prevalence % (95% UI) | Year 3: difference, pp (95% UI) | Year 5: prevalence % (95% UI) | Year 5: difference, pp (95% UI) |
|---|---|---|---|---|
| No intervention | 17.8 (17.4–18.1) | — | 18.1 (17.7–18.6) | — |
| Null | 17.9 (16.8–19.1) | +0.19 (−0.94 to +1.34) | 18.3 (17.1–19.6) | +0.19 (−0.95 to +1.36) |
| Conservative | 17.2 (16.5–17.9) | −0.56 (−1.16 to +0.05) | 18.1 (17.7–18.6) | 0.00 |
| Central | 17.0 (16.2–17.9) | −0.74 (−1.54 to +0.07) | 18.0 (17.6–18.5) | −0.12 (−0.26 to +0.01) |
| Optimistic | 15.1 (12.4–18.0) | −2.68 (−5.32 to +0.27) | 15.4 (12.7–18.4) | −2.73 (−5.41 to +0.27) |

Differences are medians of paired runs versus no intervention. Figures:
`results/act4v2_prevalence.png` (Fig. 6), `results/act4v2_difference.png`,
`results/act4v2_tornado.png` (new Fig. 8).

### 4.8 Program cost (replace the cost-per-case sentence)

As an illustration conditional on the central scenario, three years of program cost per
student (MXN 141) divided by the year-3 reduction in prevalence gives roughly MXN 19,000 per
case averted (about MXN 5,300 under optimistic assumptions). Because the uncertainty
interval of the reduction includes zero, the upper bound of this ratio is undefined. These
figures exclude additional staffing for expanded physical education.

### Abstract (replace the last sentence of Results)

Using effect sizes from the Cochrane review of adolescent obesity prevention, the program
was projected to reduce adolescent obesity by 0.7 pp (95% UI −1.5 to +0.1) by the end of a
three-year program, with larger reductions only if effects accumulate and are sustained.

### Discussion — "The school program" (replace the paragraph)

The simulated reduction in the central scenario is small (0.7 pp at the end of the program),
its uncertainty interval includes zero, and it fades if the effect is not sustained. This
follows directly from the inputs: in the most recent Cochrane review, combined diet and
activity interventions in adolescents had little or no effect on BMI and a small, uncertain
effect on zBMI (Spiga et al., 2024). The program is also education-heavy, which sits uneasily
with the observation that knowledge alone does not translate into purchases. Component B,
which brings students into the nanostore environment, is the element most directly connected
to our retail findings and the one least represented in existing trials. Whether any effect
persists after the program is the assumption that most changes the conclusion, and it is what
a controlled evaluation with follow-up should measure.

### Other places to update

- Section 1 (fourth contribution) and Section 7: replace "meaningful reduction" with "a small reduction whose size and persistence are uncertain".
- Section 2.5: cite Spiga et al. (2024) as the current adolescent review (Brown et al. 2019 is superseded) and add it to the references.
- Section 3.8: components A–D remain the program description; remove any claim that their effects were simulated separately.
- Figure 1: "RQ4: Monte Carlo, 5 scenarios × 5,000 runs, Cochrane-based effect".
- Section 4.8: the pilot target "+25% in nutrition score (48% → 73%)" is +25 percentage points.
- Delete the [NOTE:] blocks in 3.8, after Table 4 and after Table 9.

**Reference to add:** Spiga, F., Tomlinson, E., Davies, A. L., Moore, T. H. M., Dawson, S.,
Breheny, K., Savović, J., Hodder, R. K., Wolfenden, L., Higgins, J. P. T., and Summerbell, C. D.
(2024). Interventions to prevent obesity in children aged 12 to 18 years old. *Cochrane
Database of Systematic Reviews*, 5:CD015330. https://doi.org/10.1002/14651858.CD015330.pub2

## 5. Open items

1. **Secular trend (+0.01 z/year):** an assumption; it applies equally to all scenarios and barely changes the differences.
2. **Silveira et al. (2013):** the abstract could not be read online; confirm the CI (−0.55 to −0.11) against the full text if the paper is cited.
