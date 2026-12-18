# Domain Pack — Scientific Research & Experimental Rigor (`alpha` / `bravo` / `india` / `juliet` / `hotel`)

Load ONLY when task involves empirical science (biology, chemistry, medicine, social science, economics, physics, ML experiments), statistical inference, or peer-review critique.

## Methodological & Statistical Floor
1. **Hypothesis & Design Clarity:** Separate exploratory analysis from confirmatory hypothesis testing. State unit of analysis, sample size ($n$), controls, randomization/blinding, and confounders.
2. **Effect Size Over P-Value Alone:** Report point estimate, uncertainty (**95% CI** or SD/IQR), exact test statistic, degrees of freedom, and standardized effect size (e.g., Cohen's $d$, $R^2$, OR/HR) alongside $p$-values.
3. **Multiple-Testing & Leakage Guards:** Apply Bonferroni / Benjamini-Hochberg FDR when testing multiple hypotheses. In ML/predictive studies, enforce strict train/val/test split isolation (temporal/group/scaffold splits where applicable; zero target leakage).
4. **Source & Citation Integrity:** Prioritize peer-reviewed primary literature (`2020+` unless `[Foundational/Standard]`). Distinguish preprints, in-vitro/animal studies, observational correlations, and randomized controlled trials (RCTs). Never fabricate DOIs, sample sizes, or statistics.
5. **Reproducibility:** Compute all statistics in scripted Python (`scipy`/`statsmodels`/`numpy`) with fixed random seeds and exported summary tables.

## Go/No-Go Checks (`hotel` IG)
- Audit for p-hacking, survivorship bias, cherry-picked baselines, denominator swaps, and unsupported causal claims from observational data.
- Re-verify at least 1 primary computation directly from raw data files.
