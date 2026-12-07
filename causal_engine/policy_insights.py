"""
CAFE-MH Evidence-Based Policy Recommendation Engine
Transforms validated causal estimates, uncertainty bounds, and refutation checks into actionable insights.
"""

from typing import Dict, List, Optional, Any
from causal_engine.schemas import CausalEstimateResult, PolicyRecommendation, RefutationResult

class PolicyRecommendationEngine:
    """
    Translates causal estimates into evidence-linked policy guidance:
    1. Evaluates direction and statistical significance of treatment effect (CI excludes zero in favorable direction).
    2. Checks overlap and positivity validity.
    3. Assesses refutation pass rate.
    4. Identifies top beneficiary and uncertain districts based on CATE.
    5. Formulates transparent caveats without arbitrary confidence scores.
    """
    @staticmethod
    def generate_recommendation(
        policy_name: str,
        estimate_res: CausalEstimateResult,
        refutations: List[RefutationResult]
    ) -> PolicyRecommendation:
        estimate = estimate_res.estimate
        ci_lower = estimate_res.ci_lower
        ci_upper = estimate_res.ci_upper
        p_val = estimate_res.p_value
        
        # Outcome is flood damage: negative effect means REDUCTION in damage (favorable)
        is_favorable = estimate < 0
        is_stat_sig = (ci_upper < 0) if is_favorable else (ci_lower > 0)
        
        # Check refutations
        failed_refutations = [r for r in refutations if r.status == "FAIL"]
        warning_refutations = [r for r in refutations if r.status == "WARNING"]
        
        # Check overlap
        overlap = estimate_res.overlap_diagnostics
        overlap_ok = overlap.has_sufficient_overlap if overlap else True
        
        # Determine recommendation tier
        caveats = []
        if not overlap_ok:
            action = "FURTHER_EVALUATION"
            priority = "RESEARCH_PRIORITY"
            headline = f"Caution: Substantial overlap imbalance limits causal certainty for {policy_name}"
            evidence = (
                f"Although point estimate is {estimate:.3f}, common support across covariate strata is constrained. "
                "Causal inference cannot be reliably generalized across all districts without further stratified sampling."
            )
            caveats.append("Severe covariate overlap violations detected; unadjusted extrapolation risk.")
        elif is_favorable and is_stat_sig and len(failed_refutations) == 0:
            action = "SUPPORT"
            priority = "HIGH"
            headline = f"Empirical evidence supports positive causal impact of {policy_name}"
            evidence = (
                f"Under Double Machine Learning / Causal Forest estimation, {policy_name} caused an estimated "
                f"{abs(estimate):.2f} unit reduction in flood damage (95% CI: [{ci_lower:.2f}, {ci_upper:.2f}], p={p_val:.4f}). "
                f"All {len(refutations)} refutation tests passed, confirming robustness against placebo and model perturbation."
            )
        elif is_favorable and not is_stat_sig:
            action = "FURTHER_EVALUATION"
            priority = "MEDIUM"
            headline = f"Directional benefit observed for {policy_name}, but statistical uncertainty remains"
            evidence = (
                f"Point estimate indicates damage reduction ({estimate:.3f}), but 95% confidence interval "
                f"[{ci_lower:.3f}, {ci_upper:.3f}] spans zero. Statistical power may be insufficient to rule out null effect."
            )
            caveats.append("Wide confidence interval; additional panel observation years required.")
        elif not is_favorable and is_stat_sig:
            action = "TARGETED_MODIFICATION"
            priority = "HIGH"
            headline = f"Unfavorable outcome trend detected under {policy_name} implementation"
            evidence = (
                f"Model estimates an increase in observed damage metric ({estimate:.3f}, 95% CI: [{ci_lower:.3f}, {ci_upper:.3f}]). "
                "Investigate potential structural maladaptation, unintended urbanization incentives, or reporting artifacts."
            )
            caveats.append("Potential maladaptation or increased asset reporting bias in treated jurisdictions.")
        else:
            action = "CAUTION"
            priority = "MEDIUM"
            headline = f"Mixed causal signals for {policy_name}"
            evidence = (
                f"Estimated effect is {estimate:.3f} with elevated uncertainty. "
                f"Refutation checks produced {len(warning_refutations)} warnings."
            )
            
        if failed_refutations:
            caveats.append(f"Failed {len(failed_refutations)} refutation checks: {failed_refutations[0].test_name}")
            
        # Extract top beneficiary districts from CATE observations
        top_beneficiaries = []
        uncertain_districts = []
        if estimate_res.heterogeneous_effects:
            # Sorted by strongest negative effect
            top_beneficiaries = [
                d.district_name for d in estimate_res.heterogeneous_effects[:5]
                if d.cate_estimate < 0
            ]
            uncertain_districts = [
                d.district_name for d in estimate_res.heterogeneous_effects[-5:]
                if d.ci_lower <= 0 <= d.ci_upper or d.cate_estimate >= 0
            ]
            
        return PolicyRecommendation(
            recommendation_id=f"REC_{policy_name.upper().replace(' ', '_')[:12]}",
            policy_name=policy_name,
            action_type=action,
            priority_level=priority,
            headline=headline,
            evidence_summary=evidence,
            causal_effect_magnitude=f"{estimate:+.3f} (95% CI: [{ci_lower:.3f}, {ci_upper:.3f}])",
            statistical_robustness=f"Refutations: {len(refutations) - len(failed_refutations)}/{len(refutations)} passed",
            top_beneficiary_districts=top_beneficiaries,
            districts_with_uncertain_effects=uncertain_districts,
            policy_caveats=caveats,
            sdg_alignment="SDG 13 - Climate Action (Target 13.1: Strengthen resilience & adaptive capacity to climate hazards)"
        )
