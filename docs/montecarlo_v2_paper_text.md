# Monte Carlo v2 — revision notes and manuscript text

Generated with `python src/act4_montecarlo_v2.py` (5,000 runs, seed 42).
Parameters: `data/montecarlo_v2_parameters.json`.

## 1. What the v1 code actually did

The model described in the manuscript draft (Eq. 5, components A–D with effects in
percentage points, Table 4) is not implemented in the code. `act4_montecarlo_intervention.py`
simulates the BMI of a 1,000-student cohort with a single combined effect (−0.17 kg/m²,
physical activity + nutrition). Answers to the open notes in the draft:

| Note | Answer |
|---|---|
| (i) Is ΔO annual or one-time? | Annual and cumulative: `cur = cur + g + eff` runs every year, so a roughly one-year total effect is counted five times (−0.17 × 0.8 × 5 = −0.68 kg/m²). |
| (ii) Why does "no intervention" equal 31.9%? | 31.9% is not a baseline; it is year-5 obesity without intervention. At year 0 the cohort is at ~15%. It rises because the obesity cut-off stays at 26.0 (age 12) while BMI grows 0.45 kg/m² per year, an artefact of not using age-specific cut-offs. |
| (iii) How does "Conservative" give −2.1 pp? | It is not "50% efficacy": it is the upper CI bound (−0.06 kg/m²) × adherence 0.8, accumulated over five years. "Optimistic" uses the lower bound (−0.29). That the −5.7 pp central result equals 1.2 + 1.8 + 0.9 + 1.8 is a coincidence. |
| (iv) 62% of variance due to B and D? | Not produced by the code, which has no separate components. The claim should be removed. |
| (v) Source of 31.9% | None; see (ii). ENSANUT 2020–2022 reports 17.2% obesity among adolescents aged 12–19. |
| "Program fails +0.1" | This is the `null_robustness` scenario; the code gives 31.87 vs. 31.87, a difference of ≈ 0. |

## 2. What changes in v2

1. Meta-analytic effects are treated as total effects reached during the program, not annual increments.
2. The population is modelled on the age-standardised BMI z-score, so WHO cut-offs (z > +1 overweight, z > +2 obesity) do not move with age. The distribution is calibrated to ENSANUT 2020–2022 (41.1% overweight + obesity, 17.2% obesity).
3. Medians and 95% uncertainty intervals of the difference from no intervention are reported, using common random numbers, together with a one-way sensitivity analysis.
4. Scenarios are defined by explicit implementation assumptions (adherence, accrual, retention) and share the same literature effect.

Key result: the central scenario gives −0.85 pp at year 3 (end of program) and −0.22 pp at year 5, not −5.7 pp. Only the optimistic scenario (effect gained every program year and fully sustained) reaches about −3 pp.

---

## 3. Replacement text for the manuscript

### 3.8 School program and Monte Carlo simulation (replace from "Youth obesity prevalence O(t)…" through Table 4)

We projected the effect of the program on adolescent obesity with a Monte Carlo scenario
analysis. Because BMI rises with age, the population is modelled on the age-standardised BMI
z-score, for which the WHO cut-offs (z > +1 overweight, z > +2 obesity) do not change with age.
The baseline distribution was assumed normal, z ~ N(μ, σ), and calibrated so that 41.1% of
adolescents are above +1 and 17.2% above +2, matching the 2020–2022 national survey for ages
12–19 (Shamah-Levy et al., 2023); this gives μ = 0.688 and σ = 1.386. In year *t*, prevalence is

$$O(t) = 1 - \Phi\!\left(\frac{2 - \mu - \sum_{s\le t}\tau_s - \Delta z(t)}{\sigma}\right), \qquad (5)$$

where τ_s ~ N(0.01, 0.005) is a secular trend in mean z (an assumption applied identically to all
scenarios) and Δz(t) is the program effect. The effect is taken from meta-analyses of school-based
interventions combining physical activity and nutrition, E ~ N(−0.17, 0.059) kg/m², with the
standard deviation derived from the published 95% CI as (UB − LB)/3.92, and converted to z units by
dividing by 2.96 kg/m² (the population SD of BMI, 4.1 kg/m², divided by σ). Because meta-analytic
estimates are total effects at follow-up, the base model applies E once, scaled by adherence, and
holds it for the three program years; after the program ends the effect decays by a retention
factor per year. Table 4 lists the scenarios. In each of 5,000 iterations the model draws one
effect quantile and one trend path, shared by all scenarios (common random numbers), so that
differences between scenarios reflect assumptions rather than simulation noise. We report the
mean prevalence, the median difference from no intervention and its 2.5th–97.5th percentile
interval (95% uncertainty interval, UI). A one-way sensitivity analysis moves each assumption
between plausible bounds while holding the others at central values. The simulation answers the
question "what would happen if the program performed as the literature suggests?", not "what will
the program achieve?".

**Table 4: Scenario definitions.** All active scenarios use the same effect distribution; they differ in implementation assumptions.

| Scenario | Effect source | Adherence | Accrual during 3 program years | Retention per year after program |
|---|---|---|---|---|
| No intervention | — | — | — | — |
| Long-term null | Long-term follow-up, N(0.00, 0.023) kg/m² | 0.8 | Once | 1.0 |
| Conservative | Physical activity + nutrition, N(−0.17, 0.059) | 0.6 | Once | 0 (effect ends with program) |
| Central | Physical activity + nutrition | 0.8 | Once | 0.5 |
| Optimistic | Physical activity + nutrition | 1.0 | Added every program year (3×) | 1.0 (fully sustained) |

### 4.7 Monte Carlo projections (RQ4) (replace text and Table 9)

Table 9 and Figure 6 report the scenarios at the end of the program (year 3) and two years later
(year 5). In the central scenario, obesity prevalence at year 3 was 0.85 pp lower than with no
intervention (95% UI 0.28–1.42), equivalent to about 850 cases averted per 100,000 students; by
year 5, as the effect decays, the difference fell to 0.22 pp (0.07–0.37). The conservative scenario
gave a 0.64 pp reduction at year 3 and none at year 5. Only under the optimistic assumption that the
effect is gained anew each program year and fully sustained did the reduction reach about 3 pp
(year 5: 3.10 pp; 95% UI 1.05–5.01). The long-term null scenario was centred on zero (95% UI −0.23 to
+0.23). The one-way sensitivity analysis (Figure 8) shows that the result depends most on whether
the effect persists after the program (retention 0 to 1: 0 to 0.86 pp at year 5) and on whether
it accumulates across program years (0.22 vs 0.65 pp), followed by the uncertainty in the
meta-analytic effect itself (0.07 to 0.36 pp). Monte Carlo standard errors of the mean differences
were ≤ 0.014 pp.

**Table 9: Adolescent obesity prevalence (BMI z > +2) by scenario. 5,000 runs; baseline 17.2%.**

| Scenario | Year 3: prevalence % (95% UI) | Year 3: difference, pp (95% UI) | Year 5: prevalence % (95% UI) | Year 5: difference, pp (95% UI) |
|---|---|---|---|---|
| No intervention | 17.8 (17.4–18.1) | — | 18.1 (17.7–18.6) | — |
| Long-term null | 17.8 (17.4–18.2) | 0.00 (−0.23 to +0.23) | 18.1 (17.7–18.6) | 0.00 (−0.23 to +0.23) |
| Conservative | 17.1 (16.6–17.6) | −0.64 (−1.07 to −0.21) | 18.1 (17.7–18.6) | 0.00 |
| Central | 16.9 (16.3–17.6) | −0.85 (−1.42 to −0.28) | 17.9 (17.5–18.4) | −0.22 (−0.37 to −0.07) |
| Optimistic | 14.7 (12.8–16.7) | −3.06 (−4.92 to −1.04) | 15.1 (13.1–17.1) | −3.10 (−5.01 to −1.05) |

Differences are medians of paired runs versus no intervention. Figures: `results/act4v2_prevalence.png` (Fig. 6), `results/act4v2_difference.png`, `results/act4v2_tornado.png` (new Fig. 8).

### 4.8 Program cost (replace the cost-per-case sentence)

As an illustration conditional on the central scenario, three years of program cost per student
(MXN 141) divided by the year-3 reduction in prevalence gives roughly MXN 16,500 per case averted
(MXN 4,600 under optimistic assumptions); if the effect decays as assumed, the cost per case still
averted at year 5 rises to about MXN 65,000. These figures inherit all the uncertainty of the
simulation and exclude additional staffing for expanded physical education.

### Abstract (replace the last sentence of Results)

Under literature-based effect sizes, the program was projected to reduce adolescent obesity by
0.9 pp (95% UI 0.3–1.4) by the end of a three-year program, and by about 3 pp only if effects
accumulate and are fully sustained.

### Discussion — "The school program" (replace first two sentences)

The simulated reduction in the central scenario is modest (0.9 pp at the end of the program) and
fades if the effect is not sustained, which is consistent with reviews reporting small average
effects of school-based prevention and less consistent effects in adolescents (Brown et al., 2019).
Whether effects persist after the program is the assumption that most changes the conclusion, and
it is what a controlled evaluation with follow-up should measure.

### Other places to update

- Section 1 (fourth contribution) and Section 7: remove "meaningful reduction"; say "a modest reduction whose persistence is uncertain".
- Section 3.8 components A–D stay as the program description, but remove any claim that their effects were simulated separately.
- Figure 1: "RQ4: Monte Carlo, 5 scenarios × 5,000 runs, literature-based effect".
- Delete the [NOTE:] blocks in 3.8, after Table 4 and after Table 9.

---

## 4. Open items (not resolved by the code)

1. **Verify the effect-size sources.** The entries in `docs/references.bib` are inconsistent:
   - `silveira2013school`: the v1 parameter file says *Preventive Medicine*; the .bib entry says *Jornal de Pediatria* 2013, 89(1):62–69, with the title of a different Silveira paper (2011). Confirm which is meant.
   - `cochrane_school_bmi`: cited as "NCBI Bookshelf". Locate in Brown et al. (2019, Cochrane CD001871) the exact −0.17 kg/m² (95% CI −0.29 to −0.06), its age group and whether it is BMI or BMI z-score. If the combined effect is smaller for adolescents (13–18), the central scenario should use that estimate.
   - `brown2020adolescent` (BMC Public Health) and `long_term_school_2021` (Hodder, *Nutrients*): no volume, pages or DOI; confirm they exist as cited.
2. **BMI SD (4.1 kg/m²):** confirm the source. It only affects the kg/m² → z conversion (sensitivity range 3.5–4.7: 0.19–0.26 pp).
3. **Secular trend (+0.01 z/year):** an assumption; it applies equally to all scenarios and barely changes the differences.
