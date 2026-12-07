"""Creates SYNTHETIC test data so the app can be demonstrated before the real
dataset is approved. Do NOT submit results from this file as research data."""
import numpy as np, pandas as pd
rng = np.random.default_rng(26)
n = 600
site = rng.choice([f"S{i}" for i in range(1, 7)], n)
source = np.where(np.isin(site, ["S1", "S2", "S5"]), "River", "Well")
date = pd.to_datetime("2023-01-01") + pd.to_timedelta(rng.integers(0, 330, n), unit="D")
ph = np.clip(rng.normal(np.where(source == "River", 7.6, 6.8), 0.5), 4.5, 9.5)
cond = np.clip(rng.normal(np.where(source == "River", 90, 130), 30), 20, None)
tds = cond * 0.64 + rng.normal(0, 8, n)
pb = np.clip(6 - 1.1 * (ph - 7) + 0.02 * cond + rng.lognormal(0, 0.5, n) - 1.6, 0.1, None)
df = pd.DataFrame({"Site": site, "Source": source, "Date": date.date, "pH": ph.round(2),
                   "Conductivity": cond.round(1), "TDS": tds.round(1), "Pb": pb.round(2)})
df = df.sort_values("Date").reset_index(drop=True)
df.loc[rng.choice(n, 15, replace=False), "pH"] = np.nan          # missing
df["Pb"] = df["Pb"].astype(object)
df.loc[rng.choice(n, 10, replace=False), "Pb"] = "n/a"           # text artifact
df.loc[rng.choice(n, 3, replace=False), "Pb"] = -1.0              # invalid
df.loc[rng.choice(n, 2, replace=False), "pH"] = 15.5            # invalid
df = pd.concat([df, df.sample(12, random_state=1)], ignore_index=True)  # duplicates
df.to_csv("data/raw/water_metals.csv", index=False)
print("demo rows:", len(df))
