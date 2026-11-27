"""
ACT 4 (v2) — Monte-Carlo scenario analysis of the school program
=================================================================
Revision of act4_montecarlo_intervention.py. Three problems in v1 are fixed:

1. v1 added the meta-analytic effect EVERY year (cur = cur + g + eff), so a
   ~1-year total effect was counted five times. v2 applies it once per
   scenario rules (see `effect_path`), with explicit post-program retention.
2. v1 used fixed age-12 cut-offs while BMI grew 0.45 kg/m2/yr, so obesity in
   the no-intervention cohort rose artificially from ~15% to 31.9%. v2 works
   on the age-standardised BMI z-score, where WHO cut-offs (z > +1, z > +2)
   are age-independent, calibrated to ENSANUT 2020-2022 adolescents.
3. v1 reported means only. v2 reports median and 95% uncertainty intervals of
   the difference vs. no intervention, using common random numbers, plus a
   one-way sensitivity analysis.

Prevalence is computed analytically (z ~ Normal(mu_t, sigma)), so the Monte
Carlo propagates parameter uncertainty only, not finite-cohort noise.

Inputs:   data/montecarlo_v2_parameters.json
Outputs:  results/act4v2_*.csv / .md / .png

Usage:
    python src/act4_montecarlo_v2.py
    python src/act4_montecarlo_v2.py --runs 1000 --seed 7
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
PARAMS = ROOT / "data" / "montecarlo_v2_parameters.json"
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True, parents=True)

PAL = {"no_intervention": "#8a7d6e", "null_long_term": "#b8332a", "conservative": "#b8862a",
       "central": "#1d4e89", "optimistic": "#2d5e3e"}


def calibrate(base):
    """Normal z-score distribution matching ENSANUT overweight+obesity and obesity shares."""
    a = norm.ppf(1 - base["target_overweight_plus_obesity"])   # (1 - mu) / sigma
    b = norm.ppf(1 - base["target_obesity"])                   # (2 - mu) / sigma
    sigma = 1.0 / (b - a)
    mu = 1.0 - a * sigma
    return mu, sigma


def effect_path(E, sc, duration, horizon):
    """Effect level (kg/m2) in each year 1..horizon for one scenario; E is the meta-analytic total effect."""
    level = np.zeros(horizon)
    for t in range(1, horizon + 1):
        if t <= duration:
            level[t - 1] = E * (t if sc["accrual"] == "per_program_year" else 1)
        else:
            level[t - 1] = level[duration - 1] * sc["retention_after_program"] ** (t - duration)
    return level * sc["adherence"]


def simulate(params, n_runs, rng, overrides=None, effect_quantile=None):
    """Return prevalence arrays [scenario][run, year] for overweight+ and obesity."""
    base, prog = params["baseline_population"], params["program"]
    mu0, sigma = calibrate(base)
    sd_bmi = (overrides or {}).get("sd_bmi_kg_m2", base["sd_bmi_kg_m2"])
    kg_per_z = sd_bmi / sigma
    H = prog["horizon_years"]
    duration = (overrides or {}).get("duration_years", prog["duration_years"])

    # common random numbers: same effect quantile and same secular trend across scenarios
    u = rng.standard_normal(n_runs) if effect_quantile is None else np.full(n_runs, norm.ppf(effect_quantile))
    trend = rng.normal(base["secular_trend_z_per_year_mean"], base["secular_trend_z_per_year_sd"], (n_runs, H))
    mu_t = mu0 + np.cumsum(trend, axis=1)

    out = {}
    for name, sc in params["scenarios"].items():
        if overrides and name == "central":
            sc = {**sc, **{k: v for k, v in overrides.items() if k in sc}}
        dz = np.zeros((n_runs, H))
        if sc["effect"] is not None:
            e = params["effects_kg_m2"][sc["effect"]]
            E = e["mean"] + u * (e["ci_upper"] - e["ci_lower"]) / 3.92
            dz = np.array([effect_path(Ei, sc, duration, H) for Ei in E]) / kg_per_z
        m = mu_t + dz
        out[name] = {"overweight": 100 * norm.sf((1 - m) / sigma),
                     "obesity": 100 * norm.sf((2 - m) / sigma)}
    return out, (mu0, sigma, kg_per_z)


def summarize(sim, years, cost_per_student):
    ref = sim["no_intervention"]["obesity"]
    rows = []
    for name, s in sim.items():
        for y in years:
            prev = s["obesity"][:, y - 1]
            d = prev - ref[:, y - 1]
            row = {"scenario": name, "year": y,
                   "obesity_mean": prev.mean(),
                   "obesity_p2.5": np.percentile(prev, 2.5), "obesity_p97.5": np.percentile(prev, 97.5),
                   "overweight_plus_mean": s["overweight"][:, y - 1].mean(),
                   "diff_pp_mean": d.mean(), "diff_pp_median": np.median(d),
                   "diff_pp_p2.5": np.percentile(d, 2.5), "diff_pp_p97.5": np.percentile(d, 97.5),
                   "diff_pp_mcse": d.std(ddof=1) / np.sqrt(len(d)),
                   "cases_averted_per_100k_median": -np.median(d) * 1000}
            row["cost_per_case_averted_mxn_median"] = (
                cost_per_student / (-np.median(d) / 100) if name not in ("no_intervention", "null_long_term")
                and np.median(d) < 0 else np.nan)
            rows.append(row)
    return pd.DataFrame(rows)


def one_way(params, n_runs, seed):
    sw, prog, H = params["sensitivity_one_way"], params["program"], params["program"]["horizon_years"]
    def central_diff(overrides=None, q=None):
        sim, _ = simulate(params, n_runs, np.random.default_rng(seed), overrides, q)
        return np.median(sim["central"]["obesity"][:, H - 1] - sim["no_intervention"]["obesity"][:, H - 1])
    rows = []
    for k, (lo, hi) in ((k, v) for k, v in sw.items() if not k.startswith("_")):
        if k == "effect_quantile":
            vals = [central_diff(q=lo), central_diff(q=hi)]
        else:
            vals = [central_diff({k: lo}), central_diff({k: hi})]
        rows.append({"parameter": k, "low_value": lo, "high_value": hi,
                     "diff_pp_at_low": vals[0], "diff_pp_at_high": vals[1]})
    df = pd.DataFrame(rows)
    df["range"] = (df.diff_pp_at_low - df.diff_pp_at_high).abs()
    return df.sort_values("range"), central_diff()


def plot_fan(sim, path):
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for name, s in sim.items():
        p = s["obesity"]
        x = np.arange(1, p.shape[1] + 1)
        ax.plot(x, p.mean(0), marker="o", lw=2.2, label=name, color=PAL.get(name, "k"),
                ls="--" if name == "no_intervention" else "-", zorder=3 if name == "no_intervention" else 2)
        ax.fill_between(x, np.percentile(p, 2.5, 0), np.percentile(p, 97.5, 0), alpha=0.12, color=PAL.get(name, "k"))
    ax.set_xlabel("Year"); ax.set_ylabel("Obesity prevalence, BMI z > +2 (%)")
    ax.set_title("Projected adolescent obesity by scenario (mean, 95% UI)", fontweight="bold")
    ax.legend(); plt.tight_layout(); plt.savefig(path, bbox_inches="tight"); plt.close()


def plot_diff(sim, path, year):
    ref = sim["no_intervention"]["obesity"][:, year - 1]
    names = [n for n in sim if n != "no_intervention"]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.boxplot([sim[n]["obesity"][:, year - 1] - ref for n in names], whis=(2.5, 97.5),
               showfliers=False, tick_labels=names)
    ax.axhline(0, color="black", lw=0.7, ls=":")
    ax.set_ylabel(f"Difference vs. no intervention, year {year} (pp)")
    ax.set_title("Simulated effect on obesity prevalence (box: IQR, whiskers: 95% UI)", fontweight="bold")
    plt.tight_layout(); plt.savefig(path, bbox_inches="tight"); plt.close()


def plot_tornado(df, center, path):
    fig, ax = plt.subplots(figsize=(9, 4.5))
    y = np.arange(len(df))
    lo = df[["diff_pp_at_low", "diff_pp_at_high"]].min(axis=1); hi = df[["diff_pp_at_low", "diff_pp_at_high"]].max(axis=1)
    ax.barh(y, hi - lo, left=lo, color="#1d4e89", alpha=0.8)
    ax.axvline(center, color="black", lw=1)
    ax.set_yticks(y); ax.set_yticklabels([f"{p} ({a} – {b})" for p, a, b in zip(df.parameter, df.low_value, df.high_value)])
    ax.set_xlabel("Median difference in obesity at year 5, central scenario (pp)")
    ax.set_title("One-way sensitivity analysis", fontweight="bold")
    plt.tight_layout(); plt.savefig(path, bbox_inches="tight"); plt.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=None)
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()
    params = json.load(open(PARAMS, encoding="utf-8"))
    cfg, prog = params["simulation_settings"], params["program"]
    n_runs = args.runs if args.runs is not None else cfg["n_runs_per_scenario"]
    seed = args.seed if args.seed is not None else cfg["random_seed"]

    sim, (mu0, sigma, kg_per_z) = simulate(params, n_runs, np.random.default_rng(seed))
    cost = prog["cost_mxn_per_student_per_year"] * prog["duration_years"]
    summary = summarize(sim, cfg["report_years"], cost)
    tornado, center = one_way(params, n_runs, seed)

    summary.round(3).to_csv(OUT / "act4v2_summary.csv", index=False)
    tornado.round(3).to_csv(OUT / "act4v2_sensitivity.csv", index=False)
    plot_fan(sim, OUT / "act4v2_prevalence.png")
    plot_diff(sim, OUT / "act4v2_difference.png", prog["horizon_years"])
    plot_tornado(tornado, center, OUT / "act4v2_tornado.png")

    H = prog["horizon_years"]
    yr0_ob = 100 * norm.sf((2 - mu0) / sigma)
    md = [f"# Act 4 v2 — Monte-Carlo scenario analysis\n\n",
          f"{n_runs} runs per scenario, seed {seed}. Calibration: BMI z ~ N({mu0:.3f}, {sigma:.3f}); "
          f"year-0 obesity {yr0_ob:.1f}%; 1 z unit = {kg_per_z:.2f} kg/m2.\n\n",
          ]
    for y in (prog["duration_years"], H):
        md.append(f"## Year {y}\n\n| Scenario | Obesity % (95% UI) | Diff. vs none, pp: median (95% UI) | MXN per case averted |\n|---|---|---|---|\n")
        for _, r in summary[summary.year == y].iterrows():
            c = "—" if np.isnan(r.cost_per_case_averted_mxn_median) else f"{r.cost_per_case_averted_mxn_median:,.0f}"
            md.append(f"| {r.scenario} | {r.obesity_mean:.1f} ({r['obesity_p2.5']:.1f}–{r['obesity_p97.5']:.1f}) | "
                      f"{r.diff_pp_median:+.2f} ({r['diff_pp_p2.5']:+.2f} to {r['diff_pp_p97.5']:+.2f}) | {c} |\n")
        md.append("\n")
    md.append("\n## One-way sensitivity (central, year 5, median diff. pp)\n\n| Parameter | Low → diff | High → diff |\n|---|---|---|\n")
    for _, r in tornado.iloc[::-1].iterrows():
        md.append(f"| {r.parameter} | {r.low_value} → {r.diff_pp_at_low:+.2f} | {r.high_value} → {r.diff_pp_at_high:+.2f} |\n")
    (OUT / "act4v2_summary.md").write_text("".join(md), encoding="utf-8")
    print("".join(md))


if __name__ == "__main__":
    main()
