"""Turns the four raw CSVs into small JSON files the dashboard reads.
Usage:  python pipeline/build_dashboard_data.py
Logic mirrors Electricity_Demand_Project.ipynb (cleaning rules, features, clustering, PCA)."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
import model_results as M

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "frontend" / "data"
OUT.mkdir(parents=True, exist_ok=True)
REGIONS = ["NR", "WR", "SR", "ER", "NER"]
REG = {"National Hourly Demand": "National", "Northern Region Hourly Demand": "NR", "Western Region Hourly Demand": "WR",
       "Eastern Region Hourly Demand": "ER", "Southern Region Hourly Demand": "SR", "North-Eastern Region Hourly Demand": "NER"}
EXCLUDE = ["DVC", "Essar steel", "AMNSIL", "BALCO", "Railways_NR ISTS", "Railways_ER ISTS", "RIL JAMNAGAR",
           "Hindustan Zinc", "Welspun", "DD", "DNH", "DNHDDPDCL"]
GEN = ["thermal_mw", "solar_mw", "hydro_mw", "wind_mw", "nuclear_mw", "gas_mw", "others_mw"]
r = lambda x, n=2: None if pd.isna(x) else round(float(x), n)
rl = lambda s, n=2: [r(v, n) for v in s]

def dump(name, obj):
    (OUT / f"{name}.json").write_text(json.dumps(obj, separators=(",", ":")))
    print(f"  {name}.json  {(OUT / f'{name}.json').stat().st_size / 1024:.0f} kB")

print("Loading ...")
hourly = pd.read_csv(DATA / "study1_hourly.csv", low_memory=False, usecols=["datetime", *REG])
states = pd.read_csv(DATA / "study3_states.csv", parse_dates=["date"])
daily = pd.read_csv(DATA / "study1_daily.csv", parse_dates=["date"])
scada = pd.read_csv(DATA / "study2_scada.csv", low_memory=False,
                    usecols=["date", "time", "freq_hz", "demand_met_mw", "net_demand_met_mw", *GEN])
hourly["datetime"] = pd.to_datetime(hourly["datetime"])
H = hourly.sort_values("datetime").set_index("datetime").rename(columns=REG)
nat = H["National"]

# ---------- demand ----------
print("Demand ...")
d_nat = nat.resample("D").mean() / 1000
weekly = (H.resample("W").mean() / 1000)
q90 = nat.quantile(.9)
ev = pd.DataFrame({"high": nat > q90, "hour": nat.index.hour, "month": nat.index.month, "weekend": nat.index.dayofweek >= 5})
ev["summer"] = ev.month.isin([4, 5, 6])
p = {"P(High)": ev.high.mean(), "P(Summer)": ev.summer.mean(), "P(High | Summer)": ev.loc[ev.summer, "high"].mean(),
     "P(High | Not summer)": ev.loc[~ev.summer, "high"].mean(), "P(High | Weekend)": ev.loc[ev.weekend, "high"].mean(),
     "P(High | Weekday)": ev.loc[~ev.weekend, "high"].mean(), "P(Summer | High)": ev.loc[ev.high, "summer"].mean()}
yr = []
for y, s in nat.groupby(nat.index.year):
    d = s.resample("D").mean().dropna() / 1000
    m, se = d.mean(), d.std(ddof=1) / np.sqrt(len(d)); t = stats.t.ppf(.975, len(d) - 1)
    yr.append({"year": int(y), "days": len(d), "mean": r(m), "lo": r(m - t * se), "hi": r(m + t * se)})
full_years = [y for y in yr if y["days"] >= 360]
cagr = (full_years[-1]["mean"] / full_years[0]["mean"]) ** (1 / (full_years[-1]["year"] - full_years[0]["year"])) - 1
hm = nat.groupby([nat.index.month, nat.index.hour]).mean().unstack() / 1000
dow = nat.groupby([nat.index.dayofweek, nat.index.hour]).mean().unstack() / 1000
desc = H.apply(lambda s: pd.Series({"mean": s.mean() / 1000, "median": s.median() / 1000, "std": s.std() / 1000, "min": s.min() / 1000,
        "max": s.max() / 1000, "skew": s.skew(), "cv": 100 * s.std() / s.mean(), "load_factor": s.mean() / s.max()})).T
hist_c, hist_e = np.histogram(nat / 1000, bins=50)
lockdown = d_nat.loc["2020-03-01":"2020-06-30"]
dump("demand", {
    "daily": {"dates": [d.strftime("%Y-%m-%d") for d in d_nat.index], "gw": rl(d_nat, 1), "gw7": rl(d_nat.rolling(7, min_periods=3).mean(), 1)},
    "weekly": {"dates": [d.strftime("%Y-%m-%d") for d in weekly.index], **{k: rl(weekly[k], 1) for k in ["NR", "WR", "SR", "ER", "NER"]}},
    "heatmap": {"months": list(range(1, 13)), "hours": list(range(24)), "gw": [[r(hm.loc[m, h], 1) for h in range(24)] for m in range(1, 13)]},
    "weekday_curves": [rl(dow.loc[d], 1) for d in range(7)],
    "hour_prob": rl(ev.groupby("hour").high.mean(), 4), "probabilities": {k: r(v, 4) for k, v in p.items()},
    "yearly_ci": yr, "cagr_pct": r(100 * cagr), "hist": {"edges": rl(hist_e[:-1], 1), "counts": hist_c.tolist()},
    "describe": {k: {c: r(v) for c, v in row.items()} for k, row in desc.iterrows()},
    "peak_hour": int(nat.groupby(nat.index.hour).mean().idxmax()), "trough_hour": int(nat.groupby(nat.index.hour).mean().idxmin()),
    "lockdown_dip_gw": r(d_nat.loc["2019-03-01":"2019-06-30"].mean() - lockdown.mean(), 1),
})

# ---------- states ----------
print("States ...")
st = states.copy()
st["lf"] = st.energy_met_mu * 1000 / (24 * st.max_demand_met_mw)
rules = {"Non-positive energy": st.energy_met_mu <= 0, "Non-positive peak": st.max_demand_met_mw <= 0,
         "Load factor above 1.05": st.lf > 1.05, "Negative shortage": st.energy_shortage_mu < 0, "Missing energy": st.energy_met_mu.isna()}
flag = np.logical_or.reduce(list(rules.values()))
clean = st.loc[~flag & ~st.state.isin(EXCLUDE)].drop_duplicates(["date", "state"]).copy()
clean["year"] = clean.date.dt.year
top = clean.groupby("state").energy_met_mu.mean().nlargest(15)
pv = states.assign(year=states.date.dt.year).pivot_table(index="year", columns="region", values="energy_met_mu", aggfunc="sum") / 1000
ct = pd.crosstab(clean.region, clean.energy_shortage_mu > .5)
reg_tab = clean.groupby("region").agg(entities=("state", "nunique"), mean_mu=("energy_met_mu", "mean"),
                                       shortage_pct=("energy_shortage_mu", lambda s: 100 * (s > .5).mean()))
mon = clean.assign(m=clean.date.dt.month).pivot_table(index="state", columns="m", values="energy_met_mu", aggfunc="mean").dropna()
prof_n = mon.div(mon.mean(axis=1), axis=0)
gs = clean.groupby(["state", "year"]).energy_met_mu.mean().unstack()
Xc = pd.concat([prof_n, clean.groupby("state").lf.median().rename("lf"),
                ((gs[2025] / gs[2019]) ** (1 / 6) - 1).rename("cagr")], axis=1).dropna()
Xc.columns = Xc.columns.astype(str); Xs = StandardScaler().fit_transform(Xc)
sil = {k: silhouette_score(Xs, KMeans(k, n_init=20, random_state=42).fit_predict(Xs)) for k in range(2, 9)}
km = KMeans(3, n_init=50, random_state=42).fit(Xs); Xc["cluster"] = km.labels_
yearly_states = clean[clean.state.isin(top.index[:6])].groupby(["year", "state"]).energy_met_mu.mean().unstack()
dump("states", {
    "top15": {"names": top.index.tolist(), "mu": rl(top, 1)},
    "regions": {k: {c: r(v) for c, v in row.items()} for k, row in reg_tab.iterrows()},
    "yearly_twh": {"years": pv.index.tolist(), **{c: rl(pv[c], 1) for c in pv.columns}},
    "shortage_share": {reg: r(100 * ct.loc[reg, True] / ct.loc[reg].sum(), 1) for reg in ct.index},
    "top6_trend": {"years": yearly_states.index.tolist(), **{s: rl(yearly_states[s], 1) for s in yearly_states.columns}},
    "clusters": {"k": 3, "silhouette": r(silhouette_score(Xs, km.labels_)), "silhouette_by_k": {str(k): r(v) for k, v in sil.items()},
                 "members": {int(c): sorted(Xc.index[Xc.cluster == c].tolist()) for c in range(3)},
                 "profiles": {int(c): rl(prof_n.loc[Xc.index[Xc.cluster == c]].mean(), 3) for c in range(3)}},
    "cleaning": {"raw_rows": len(states), "clean_rows": len(clean), "entities": int(clean.state.nunique()),
                 "flags": {k: int(v.sum()) for k, v in rules.items()}, "excluded_entities": EXCLUDE},
})

# ---------- SCADA ----------
print("SCADA ...")
scada["ts"] = pd.to_datetime(scada.date + " " + scada.time, errors="coerce")
sc = scada.dropna(subset=["ts"]).drop_duplicates("ts").set_index("ts").sort_index()
for c in GEN + ["demand_met_mw", "net_demand_met_mw", "freq_hz"]:
    sc[c] = pd.to_numeric(sc[c], errors="coerce")
slot = sc.index.hour + sc.index.minute / 60
sc["q"] = sc.index.year.astype(str) + "-Q" + sc.index.quarter.astype(str)
duck = {}
for q in sorted(sc.q.unique()):
    if not q.endswith("Q2"): continue
    g = sc[sc.q == q].groupby(slot[sc.q == q])[["demand_met_mw", "net_demand_met_mw", "solar_mw"]].mean() / 1000
    if len(g) >= 90: duck[q] = {k: rl(g[k], 1) for k in g.columns}
mix = sc[GEN].resample("ME").sum(); share = mix.div(mix.sum(axis=1), axis=0) * 100
ramp = sc.net_demand_met_mw.diff().groupby(sc.index.hour).mean() / 1000 * 4
f = sc.freq_hz.dropna(); f = f[(f > 48) & (f < 52)]
fh, fe = np.histogram(f, bins=np.arange(49.7, 50.3, .01))
corr = sc[GEN[:4] + ["demand_met_mw", "freq_hz"]].corr()
dump("scada", {
    "range": [str(sc.index.min().date()), str(sc.index.max().date())], "rows": len(sc), "duck": duck,
    "slots": rl(np.sort(slot.unique()), 2),
    "mean_gen_gw": {c.replace("_mw", ""): r(sc[c].mean() / 1000, 1) for c in GEN},
    "solar_share_pct": r(100 * sc.solar_mw.sum() / sc[GEN].sum().sum(), 1),
    "re_share": {"months": [d.strftime("%Y-%m") for d in share.index], **{c.replace("_mw", ""): rl(share[c], 1) for c in ["solar_mw", "wind_mw", "hydro_mw"]}},
    "ramp": rl(ramp, 2), "max_evening_ramp": r(ramp.loc[16:19].max(), 1),
    "freq": {"edges": rl(fe[:-1], 2), "counts": fh.tolist(), "mean": r(f.mean(), 3), "std": r(f.std(), 3),
             "pct_below_4990": r(100 * (f < 49.90).mean(), 2), "pct_in_band": r(100 * ((f >= 49.9) & (f <= 50.05)).mean(), 1)},
    "corr": {"labels": [c.replace("_mw", "") for c in corr.columns], "m": [rl(corr[c], 2) for c in corr.columns]},
})

# ---------- PCA ----------
print("PCA ...")
num = daily.select_dtypes("number"); keep = num.columns[num.isna().mean() < .1]
Z = StandardScaler().fit_transform(SimpleImputer(strategy="median").fit_transform(num[keep]))
pca = PCA().fit(Z); cum = np.cumsum(pca.explained_variance_ratio_); pcs = pca.transform(Z)[:, :2]
load = pd.Series(pca.components_[0], index=keep).sort_values()
dump("pca", {"input_columns": len(keep), "explained": rl(pca.explained_variance_ratio_[:20] * 100, 2), "cumulative": rl(cum[:20] * 100, 1),
             "n90": int(np.argmax(cum >= .9) + 1), "points": [[r(a, 2), r(b, 2), int(y)] for (a, b), y in zip(pcs[::3], daily.date.dt.year.values[::3])],
             "loadings": {"names": pd.concat([load.head(6), load.tail(6)]).index.tolist(), "values": rl(pd.concat([load.head(6), load.tail(6)]), 3)}})

# ---------- models + overview ----------
best = min(M.REG_VALIDATION, key=lambda k: M.REG_VALIDATION[k][0])  # notebook picks the model with lowest validation MAE
dump("models", {"validation": {k: {"MAE": v[0], "MAPE": v[1], "R2": v[2]} for k, v in M.REG_VALIDATION.items()},
                "test": M.REG_TEST, "best": best, "classifiers": M.PEAK_CLASSIFIERS, "imbalance": M.IMBALANCE, "cv": M.CV_FOLDS,
                "split": {"train": "Jan 2019 - Dec 2022", "validation": "Jan - Aug 2023", "test": "Sep 2023 - Apr 2024"}})
miss = pd.Series({n: 100 * d.isna().mean().mean() for n, d in [("daily", daily), ("states", states), ("hourly", hourly), ("scada", scada)]})
ncols = lambda f: len(pd.read_csv(DATA / f, nrows=0).columns)
dump("overview", {"files": [{"file": n, "rows": len(d), "cols": ncols(n + ".csv")} for n, d in
                            [("study1_daily", daily), ("study1_hourly", hourly), ("study2_scada", scada), ("study3_states", states)]],
                  "mean_gw": r(nat.mean() / 1000, 1), "peak_gw": r(nat.max() / 1000, 1), "cagr_pct": r(100 * cagr),
                  "best_model": best, "best_mape": M.REG_TEST[best]["MAPE"], "naive_mape": M.REG_TEST["Seasonal naive (lag 168)"]["MAPE"],
                  "daily_range": [str(daily.date.min().date()), str(daily.date.max().date())],
                  "hourly_range": [str(nat.index.min().date()), str(nat.index.max().date())],
                  "missing_daily_dates": int(len(pd.date_range(daily.date.min(), daily.date.max()).difference(daily.date))),
                  "total_rows": len(daily) + len(hourly) + len(scada) + len(states)})
print("Done.")
