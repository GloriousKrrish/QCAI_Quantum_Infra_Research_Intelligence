"""
statistical_tests.py - Rigorous Statistical Hypothesis Testing & Confidence Interval Engine.

Phase 05.6 Scientific Validation:
Implements:
  1. Paired Student's t-test with normality and sample-size diagnostics.
  2. Wilcoxon signed-rank test for paired non-parametric differences.
  3. McNemar's test for paired classification error contingencies.
  4. Non-parametric bootstrap confidence intervals (95% CI).
  5. Effect size measures: Cohen's d and Cliff's delta.
  6. Multiple comparison family-wise error rate corrections: Holm-Bonferroni,
     Benjamini-Hochberg (FDR), and Bonferroni.
  7. Distribution summaries: Mean, Standard Deviation, Median, IQR, Min, Max.
"""

from __future__ import annotations
import math
from typing import List, Dict, Any, Optional, Tuple, Union
import numpy as np
import scipy.stats as stats

from .config import StatisticalTestType, CorrectionMethod
from .schemas import DistributionSummary, ComparisonTestResult


def compute_distribution_summary(
    values: Union[List[float], np.ndarray],
    failure_threshold: float = 0.50,
    failure_count: Optional[int] = None,
    total_runs: Optional[int] = None,
    n_bootstrap: int = 1000,
    seed: int = 42,
) -> DistributionSummary:
    """
    Computes rigorous descriptive statistics: mean, std, median, IQR, min, max,
    and empirical 95% confidence intervals.
    """
    arr = np.asarray(values, dtype=float)
    if len(arr) == 0:
        return DistributionSummary(
            mean=0.0,
            std=0.0,
            median=0.0,
            iqr=0.0,
            min_val=0.0,
            max_val=0.0,
            ci_lower_95=0.0,
            ci_upper_95=0.0,
            failure_rate=1.0 if total_runs else 0.0,
        )

    mean_val = float(np.mean(arr))
    std_val = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
    med_val = float(np.median(arr))
    q75, q25 = np.percentile(arr, [75, 25])
    iqr_val = float(q75 - q25)
    min_v = float(np.min(arr))
    max_v = float(np.max(arr))

    # Bootstrap 95% Confidence Interval for the mean
    if len(arr) >= 4:
        try:
            boot_res = stats.bootstrap(
                (arr,),
                np.mean,
                confidence_level=0.95,
                n_resamples=n_bootstrap,
                method="percentile",
                random_state=seed,
            )
            ci_l = float(boot_res.confidence_interval.low)
            ci_u = float(boot_res.confidence_interval.high)
        except Exception:
            # Fallback to analytical standard error interval
            se = std_val / math.sqrt(len(arr))
            ci_l = mean_val - 1.96 * se
            ci_u = mean_val + 1.96 * se
    else:
        se = (std_val / math.sqrt(len(arr))) if len(arr) > 1 else 0.0
        ci_l = mean_val - 1.96 * se
        ci_u = mean_val + 1.96 * se

    if failure_count is None:
        actual_failures = int(np.sum(arr < failure_threshold))
    else:
        actual_failures = failure_count

    tot = total_runs if total_runs is not None else len(arr)
    fail_rate = float(actual_failures / max(1, tot))

    return DistributionSummary(
        mean=round(mean_val, 4),
        std=round(std_val, 4),
        median=round(med_val, 4),
        iqr=round(iqr_val, 4),
        min_val=round(min_v, 4),
        max_val=round(max_v, 4),
        ci_lower_95=round(ci_l, 4),
        ci_upper_95=round(ci_u, 4),
        failure_rate=round(fail_rate, 4),
    )


def compute_cohens_d(x: Union[List[float], np.ndarray], y: Union[List[float], np.ndarray]) -> float:
    """Computes Cohen's d effect size for paired or independent samples."""
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    diff = arr_x - arr_y
    n = len(diff)
    if n <= 1:
        return 0.0
    sd_diff = float(np.std(diff, ddof=1))
    if sd_diff < 1e-12:
        return 0.0
    return float(np.mean(diff) / sd_diff)


def compute_cliffs_delta(x: Union[List[float], np.ndarray], y: Union[List[float], np.ndarray]) -> float:
    """
    Computes Cliff's delta non-parametric effect size:
    delta = #(x > y) - #(x < y) / (n_x * n_y) in [-1, +1].
    """
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    nx, ny = len(arr_x), len(arr_y)
    if nx == 0 or ny == 0:
        return 0.0
    more = 0
    less = 0
    for xi in arr_x:
        for yj in arr_y:
            if xi > yj:
                more += 1
            elif xi < yj:
                less += 1
    return float((more - less) / (nx * ny))


def run_paired_ttest(
    scores_a: Union[List[float], np.ndarray],
    scores_b: Union[List[float], np.ndarray],
    alpha: float = 0.05,
) -> Tuple[float, float, bool, Optional[str]]:
    """Executes paired two-sided Student's t-test."""
    arr_a = np.asarray(scores_a, dtype=float)
    arr_b = np.asarray(scores_b, dtype=float)
    warn = None
    if len(arr_a) < 10:
        warn = f"Small sample size (N={len(arr_a)} < 10). T-test normality assumptions may be fragile."

    res = stats.ttest_rel(arr_a, arr_b)
    stat = float(res.statistic) if not math.isnan(res.statistic) else 0.0
    pval = float(res.pvalue) if not math.isnan(res.pvalue) else 1.0
    is_sig = pval < alpha
    return stat, pval, is_sig, warn


def run_wilcoxon_test(
    scores_a: Union[List[float], np.ndarray],
    scores_b: Union[List[float], np.ndarray],
    alpha: float = 0.05,
) -> Tuple[float, float, bool, Optional[str]]:
    """Executes Wilcoxon signed-rank non-parametric paired test."""
    arr_a = np.asarray(scores_a, dtype=float)
    arr_b = np.asarray(scores_b, dtype=float)
    warn = None
    diff = arr_a - arr_b
    non_zero = diff[diff != 0]

    if len(non_zero) < 6:
        warn = f"Too few non-zero differences (N={len(non_zero)}). Wilcoxon power is extremely low."
        return 0.0, 1.0, False, warn

    try:
        res = stats.wilcoxon(arr_a, arr_b, zero_method="pratt")
        stat = float(res.statistic)
        pval = float(res.pvalue)
    except Exception as e:
        warn = f"Wilcoxon calculation failed: {str(e)}"
        stat, pval = 0.0, 1.0

    is_sig = pval < alpha
    return stat, pval, is_sig, warn
    diff = scores_a - scores_b
    non_zero = diff[diff != 0]

    if len(non_zero) < 6:
        warn = f"Too few non-zero differences (N={len(non_zero)}). Wilcoxon power is extremely low."
        return 0.0, 1.0, False, warn

    try:
        res = stats.wilcoxon(scores_a, scores_b, zero_method="pratt")
        stat = float(res.statistic)
        pval = float(res.pvalue)
    except Exception as e:
        warn = f"Wilcoxon calculation failed: {str(e)}"
        stat, pval = 0.0, 1.0

    is_sig = pval < alpha
    return stat, pval, is_sig, warn


def run_mcnemar_test(
    y_true: np.ndarray,
    y_pred_a: np.ndarray,
    y_pred_b: np.ndarray,
    alpha: float = 0.05,
) -> Tuple[float, float, bool, Optional[str]]:
    """
    Executes McNemar's test for paired binary classification contingencies:
      b: Model A correct, Model B incorrect
      c: Model A incorrect, Model B correct
    """
    yt = np.asarray(y_true).ravel()
    ya = np.asarray(y_pred_a).ravel()
    yb = np.asarray(y_pred_b).ravel()

    correct_a = (ya == yt)
    correct_b = (yb == yt)

    b = int(np.sum(correct_a & ~correct_b))
    c = int(np.sum(~correct_a & correct_b))

    warn = None
    total_disc = b + c
    if total_disc == 0:
        return 0.0, 1.0, False, "Models made identical predictions on all discordant samples."

    if total_disc < 25:
        # Exact two-sided binomial test
        pval = float(2.0 * min(stats.binom.cdf(min(b, c), total_disc, 0.5), 1.0 - stats.binom.cdf(min(b, c) - 1, total_disc, 0.5)))
        pval = min(1.0, pval)
        stat = float(min(b, c))
        warn = f"Discordant count (b+c={total_disc} < 25); evaluated via exact binomial distribution."
    else:
        # Edwards continuity-corrected chi-square: (|b - c| - 1)^2 / (b + c)
        chi2 = ((abs(b - c) - 1.0) ** 2) / float(total_disc)
        stat = float(chi2)
        pval = float(1.0 - stats.chi2.cdf(chi2, df=1))

    is_sig = pval < alpha
    return stat, pval, is_sig, warn


def apply_pvalue_corrections(
    p_values: List[float],
    method: CorrectionMethod = CorrectionMethod.HOLM,
) -> List[float]:
    """
    Applies family-wise error rate or False Discovery Rate multiple-comparison corrections.
    """
    m = len(p_values)
    if m <= 1 or method == CorrectionMethod.NONE:
        return p_values.copy()

    if method == CorrectionMethod.BONFERRONI:
        return [min(1.0, p * m) for p in p_values]

    indexed_p = sorted(enumerate(p_values), key=lambda x: x[1])

    if method == CorrectionMethod.HOLM:
        # Step-down Holm-Bonferroni: p_adj = min(1, max_{k <= i} (m - k + 1) * p_{(k)})
        adjusted = [0.0] * m
        current_max = 0.0
        for rank, (orig_idx, p) in enumerate(indexed_p):
            k = rank + 1
            mult = (m - k + 1) * p
            current_max = max(current_max, mult)
            adjusted[orig_idx] = min(1.0, current_max)
        return adjusted

    elif method == CorrectionMethod.BENJAMINI_HOCHBERG:
        # Step-up Benjamini-Hochberg FDR: p_adj = min_{k >= i} (m / k) * p_{(k)}
        adjusted = [0.0] * m
        current_min = 1.0
        for rank in range(m - 1, -1, -1):
            orig_idx, p = indexed_p[rank]
            k = rank + 1
            mult = (m / float(k)) * p
            current_min = min(current_min, mult)
            adjusted[orig_idx] = min(1.0, current_min)
        return adjusted

    return p_values.copy()


def compare_paired_models(
    scores_a: Union[List[float], np.ndarray],
    scores_b: Union[List[float], np.ndarray],
    metric_name: str = "Accuracy",
    test_type: StatisticalTestType = StatisticalTestType.WILCOXON,
    alpha: float = 0.05,
) -> ComparisonTestResult:
    """
    Conducts rigorous statistical comparison between two paired models across seeds/folds.
    """
    a = np.asarray(scores_a, dtype=float)
    b = np.asarray(scores_b, dtype=float)

    if len(a) != len(b):
        raise ValueError(f"Paired comparison requires equal sample lengths, got {len(a)} and {len(b)}.")

    mean_a = float(np.mean(a))
    mean_b = float(np.mean(b))
    diff = a - b
    mean_diff = float(np.mean(diff))

    # Effect sizes
    cd = compute_cohens_d(a, b)
    cliffs = compute_cliffs_delta(a, b)

    # 95% Confidence interval of the mean difference
    if len(diff) >= 4:
        try:
            boot_diff = stats.bootstrap(
                (diff,),
                np.mean,
                confidence_level=1.0 - alpha,
                n_resamples=1000,
                method="percentile",
                random_state=42,
            )
            ci = [float(boot_diff.confidence_interval.low), float(boot_diff.confidence_interval.high)]
        except Exception:
            se_d = float(np.std(diff, ddof=1) / math.sqrt(len(diff)))
            ci = [mean_diff - 1.96 * se_d, mean_diff + 1.96 * se_d]
    else:
        se_d = float(np.std(diff, ddof=1) / math.sqrt(len(diff))) if len(diff) > 1 else 0.0
        ci = [mean_diff - 1.96 * se_d, mean_diff + 1.96 * se_d]

    # Run chosen test
    warn = None
    if test_type == StatisticalTestType.PAIRED_TTEST:
        stat, pval, is_sig, warn = run_paired_ttest(a, b, alpha=alpha)
        eff_name, eff_val = "Cohen's d", cd
    elif test_type == StatisticalTestType.WILCOXON:
        stat, pval, is_sig, warn = run_wilcoxon_test(a, b, alpha=alpha)
        eff_name, eff_val = "Cliff's delta", cliffs
    else:
        stat, pval, is_sig, warn = run_paired_ttest(a, b, alpha=alpha)
        eff_name, eff_val = "Cohen's d", cd

    return ComparisonTestResult(
        metric_name=metric_name,
        model_a_mean=round(mean_a, 4),
        model_b_mean=round(mean_b, 4),
        mean_difference=round(mean_diff, 4),
        test_type=test_type.value if hasattr(test_type, "value") else str(test_type),
        test_statistic=round(stat, 4),
        p_value=round(pval, 6),
        significant_at_alpha=is_sig,
        alpha=alpha,
        effect_size_name=eff_name,
        effect_size_value=round(eff_val, 4),
        confidence_interval=[round(ci[0], 4), round(ci[1], 4)],
        sample_size_warning=warn,
    )
