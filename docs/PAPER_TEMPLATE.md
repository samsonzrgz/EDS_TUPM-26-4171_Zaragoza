# IEEE Paper Template (6-10 pages, two-column IEEE Word template -> export PDF)
File name: Zaragoza_TUPM-26-4171_IEEE_Paper.pdf
Replace every [BRACKET] with YOUR real numbers from the dashboard (outputs/tables/results.json). Never invent values.

## Title
[Precise title], e.g. "Associations Between Measured Lead Concentration and pH, Conductivity and TDS in [Site/Period]: A Flask-Based Python Analytics Application"

## Abstract (150-250 words) + 5-7 keywords
Problem (heavy-metal monitoring is slow/costly) -> Data ([n] observations, [source], [filter]) -> Methods (pandas/NumPy pipeline,
Flask app, IQR outliers, Pearson/Spearman, group comparison) -> Principal numbers (mean +/- SD of [metal], strongest r with [indicator],
group means and Cohen's d) -> Conclusion + limitation (association only).
Keywords: heavy metals, water quality, Python, NumPy, Flask, data visualization, correlation.

## I. Introduction
Engineering problem; motivation (cost/time of metal assays vs. routine sensors); research question; scope (association, no prediction);
application objectives (auth, protected dashboard, 3+ graphs, 2 animations).

## II. Literature Review (5-10 sources)
Write 1 short paragraph per theme and cite each: (a) health/environmental significance of metals, (b) metals vs. pH/conductivity/TDS studies,
(c) statistical methods (IQR rule, skewness, correlation), (d) Python/Flask tooling. Find the (b) papers yourself on Google Scholar:
"heavy metals correlation pH electrical conductivity groundwater", "lead concentration total dissolved solids correlation river water".

## III. System Architecture and Mathematical Framework
Describe Activity 10 foundation, routes (/, /register, /login, /logout[POST], /signed-out, /dashboard, /data, /run-analysis[POST], /outputs/*),
Flask-Login, Flask-WTF CSRF, hashing, SQLite, templates, analysis/ modules. Include an architecture diagram.
Equations (sample statistics, ddof = 1):
- Mean: x_bar = (1/n) sum x_i
- Variance: s^2 = (1/(n-1)) sum (x_i - x_bar)^2 ; Std: s = sqrt(s^2)  (variance in squared units)
- Skewness (Fisher-Pearson): g1 = m3 / m2^(3/2), m_k = (1/n) sum (x_i - x_bar)^k
- IQR rule: flag if x < Q1 - 1.5*IQR or x > Q3 + 1.5*IQR
- Pearson: r = sum (x_i - x_bar)(y_i - y_bar) / sqrt( sum (x_i - x_bar)^2 * sum (y_i - y_bar)^2 )
- Spearman: Pearson r computed on ranks
- Cohen's d = (mean_A - mean_B) / s_pooled

## IV. Data Processing Pipeline
Provenance + license; variable table (name, unit); unique filter; the 8 stages; cleaning decisions with the row-count table
(Dashboard -> Cleaning summary); comparison groups; PIPELINE DIAGRAM (Load -> Standardize -> Filter -> Clean -> Analyze -> Visualize -> Present -> Export).

## V. Results
Table I descriptive statistics; Table II correlations; Table III group comparison; Fig. 1-3 (+heatmap) static graphs;
Fig. 4 multi-panel of representative frames from BOTH animations; Fig. 5 multi-panel of app screenshots (sign up, sign in, dashboard, sign out).
Caption everything with n and units. No passwords/secret keys visible in screenshots.

## VI. Technical Discussion
Interpretation (association != causation; outliers != contamination); limits (sample, site, measurement method, units);
application behavior; testing performed (registration, login, logout, protected URL access when logged out, bad CSV/missing column error,
regeneration, animation play/pause); processing time from results.json "timing" (state dataset size, machine, and that it covers load-to-export).
Scalability = future consideration unless you measure it.

## VII. Conclusion
Findings (numbers), what the app enables, limitations, future work (more sites, chronological holdout validation before any predictive claim).

## References (>= 8 cited in text; verify every entry exists before use)
[1] W. McKinney, "Data structures for statistical computing in Python," in Proc. 9th Python in Science Conf., 2010, pp. 56-61.
[2] C. R. Harris et al., "Array programming with NumPy," Nature, vol. 585, pp. 357-362, 2020.
[3] J. D. Hunter, "Matplotlib: A 2D graphics environment," Comput. Sci. Eng., vol. 9, no. 3, pp. 90-95, 2007.
[4] M. Grinberg, Flask Web Development, 2nd ed. Sebastopol, CA, USA: O'Reilly Media, 2018.
[5] World Health Organization, Guidelines for Drinking-water Quality, 4th ed. incorporating the 1st addendum. Geneva, Switzerland: WHO, 2017.
[6] P. B. Tchounwou et al., "Heavy metal toxicity and the environment," in Molecular, Clinical and Environmental Toxicology (EXS, vol. 101). Basel, Switzerland: Springer, 2012, pp. 133-164.
[7] J. W. Tukey, Exploratory Data Analysis. Reading, MA, USA: Addison-Wesley, 1977.
[8] D. N. Joanes and C. A. Gill, "Comparing measures of sample skewness and kurtosis," J. Roy. Statist. Soc. D (The Statistician), vol. 47, no. 1, pp. 183-189, 1998.
[9] Technological University of the Philippines, "Activity 10: Building Web Applications with Flask," Laboratory Manual, ECE Dept., Manila, 2025.
[10] [Dataset citation: author/provider, title, year, URL, accessed date]
[11-15] [Your 5 academic papers found on Google Scholar, each cited in Section II]
