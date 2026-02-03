"""
INTEGRATION EXAMPLE: End-to-End Career Positioning Workflow

Demonstrates:
1. Batch positioning multiple candidates
2. Applying gamer-proof dampening
3. Evaluating atomic outcomes
4. Generating reports with intermediate values
5. Handling edge cases and validation
"""

import json
from typing import List, Dict, Any
from dataclasses import asdict

from l3_positioning_engine import (
    L3PositioningEngine,
    L2AggregateData,
    LevelName,
    create_default_roadmap,
)
from l3_outcomes import evaluate_all_outcomes
from gamer_proof_modifier import VelocityDecayDampener, GamerProofParameters


class CareerPositioningWorkflow:
    """Production workflow for batch candidate positioning."""
    
    def __init__(self):
        """Initialize engine and dampener."""
        self.roadmap = create_default_roadmap()
        self.engine = L3PositioningEngine(self.roadmap)
        self.dampener = VelocityDecayDampener()
    
    def position_candidates(
        self,
        candidates: List[Dict[str, Any]],
        target_level: LevelName = LevelName.SWE_3,
        apply_dampening: bool = True
    ) -> Dict[str, Any]:
        """
        Position multiple candidates and generate comprehensive report.
        
        Args:
            candidates: List of candidate dicts with L2 metrics
            target_level: Level to position candidates at
            apply_dampening: Whether to apply gamer-proof dampening
            
        Returns:
            Report dict with positioning results and recommendations
        """
        results = []
        
        for candidate_dict in candidates:
            candidate_id = candidate_dict.get("id", "UNKNOWN")
            candidate_name = candidate_dict.get("name", candidate_id)
            
            try:
                # Parse L2 data
                l2_data = L2AggregateData(
                    deliverables_shipped=candidate_dict.get("deliverables_shipped", 0),
                    ip_assets_total=candidate_dict.get("ip_assets_total", 0),
                    ritual_consistency=candidate_dict.get("ritual_consistency", 0.0),
                    framework_use_counts=candidate_dict.get("framework_use_counts", {}),
                    total_complexity_score=candidate_dict.get("total_complexity_score", 0.0),
                    unique_technologies=candidate_dict.get("unique_technologies", 0),
                    bugs_fixed=candidate_dict.get("bugs_fixed", 0),
                    code_review_quality_score=candidate_dict.get("code_review_quality_score", 0.0),
                    mentoring_sessions=candidate_dict.get("mentoring_sessions", 0),
                    peer_feedback_score=candidate_dict.get("peer_feedback_score", 0.0),
                )
                
                # Position candidate
                pos_result = self.engine.position(l2_data, target_level)
                
                # Apply gamer-proof dampening if enabled
                base_exp = pos_result.experience_score
                if apply_dampening:
                    dampened_exp, damp_intermediate = self.dampener.apply_dampening(
                        base_exp,
                        l2_data.total_complexity_score,
                        l2_data.deliverables_shipped
                    )
                else:
                    dampened_exp = base_exp
                    damp_intermediate = {}
                
                # Recalculate global ratio with dampened experience
                adjusted_global_ratio = (dampened_exp * 0.6) + (pos_result.capability_score * 0.4)
                adjusted_global_ratio = min(adjusted_global_ratio, 1.0)
                
                # Recalculate absolute score with adjusted ratio
                levels = [LevelName.SWE_1, LevelName.SWE_2, LevelName.SWE_3, LevelName.SWE_4, LevelName.SWE_5]
                target_idx = levels.index(target_level)
                
                if target_idx == 0:
                    lower_points = self.roadmap[LevelName.SWE_1].points
                    upper_points = self.roadmap[LevelName.SWE_2].points
                    adjusted_score = lower_points + (upper_points - lower_points) * adjusted_global_ratio
                else:
                    lower_level = levels[target_idx - 1]
                    lower_points = self.roadmap[lower_level].points
                    upper_points = self.roadmap[target_level].points
                    adjusted_score = lower_points + (upper_points - lower_points) * adjusted_global_ratio
                
                # Evaluate outcomes
                outcomes = evaluate_all_outcomes({
                    "deliverables_shipped": l2_data.deliverables_shipped,
                    "ip_assets_total": l2_data.ip_assets_total,
                    "ritual_consistency": l2_data.ritual_consistency,
                    "framework_use_counts": l2_data.framework_use_counts,
                    "total_complexity_score": l2_data.total_complexity_score,
                    "unique_technologies": l2_data.unique_technologies,
                    "bugs_fixed": l2_data.bugs_fixed,
                    "code_review_quality_score": l2_data.code_review_quality_score,
                    "mentoring_sessions": l2_data.mentoring_sessions,
                    "peer_feedback_score": l2_data.peer_feedback_score,
                })
                
                outcomes_passed = sum(1 for r in outcomes.values() if r.get("passed", False))
                
                # Determine gaming risk profile
                gaming_profile = self.dampener.analyze_gaming_profile(
                    l2_data.total_complexity_score,
                    l2_data.deliverables_shipped,
                    l2_data.code_review_quality_score
                )
                
                result = {
                    "id": candidate_id,
                    "name": candidate_name,
                    "base_positioning": {
                        "absolute_score": round(pos_result.absolute_position_score, 2),
                        "experience_score": round(pos_result.experience_score, 3),
                        "capability_score": round(pos_result.capability_score, 3),
                        "global_ratio": round(pos_result.global_ratio, 3),
                    },
                    "adjusted_positioning": {
                        "absolute_score": round(adjusted_score, 2),
                        "experience_score": round(dampened_exp, 3),
                        "capability_score": round(pos_result.capability_score, 3),
                        "global_ratio": round(adjusted_global_ratio, 3),
                    },
                    "eligible_levels": [lvl.value for lvl in pos_result.eligible_levels],
                    "outcomes_passed": f"{outcomes_passed}/10",
                    "gaming_profile": gaming_profile,
                    "dampening_applied": apply_dampening and damp_intermediate.get("dampening_triggered", False),
                    "dampening_penalty": round(damp_intermediate.get("penalty_ratio", 0.0), 4),
                    "recommendation": self._generate_recommendation(
                        adjusted_score,
                        outcomes_passed,
                        gaming_profile,
                        pos_result.eligible_levels
                    ),
                }
                
                results.append(result)
                
            except Exception as e:
                results.append({
                    "id": candidate_id,
                    "name": candidate_name,
                    "error": str(e),
                    "status": "FAILED",
                })
        
        return {
            "report_type": "batch_positioning",
            "target_level": target_level.value,
            "candidate_count": len(candidates),
            "results": results,
            "summary": self._generate_summary(results),
        }
    
    def _generate_recommendation(
        self,
        absolute_score: float,
        outcomes_passed: int,
        gaming_profile: str,
        eligible_levels: list
    ) -> str:
        """Generate textual recommendation based on metrics."""
        if outcomes_passed < 7:
            return "⚠️  REVIEW REQUIRED: Failed on multiple outcome criteria. Investigate gaps."
        
        if "HIGH_RISK" in gaming_profile:
            return "🚩 REJECT: Clear gaming pattern (high volume, low complexity, poor quality)."
        
        if "MEDIUM_RISK" in gaming_profile:
            return "⚡ CAUTION: Gaming indicators present, but review quality suggests good intent."
        
        if len(eligible_levels) >= 5:
            return "✅ STRONG: Eligible for all levels, passed most outcomes. Clear promotion candidate."
        
        if len(eligible_levels) >= 3:
            return "✓ GOOD: Meets requirements. Ready for advancement with continued focus."
        
        if len(eligible_levels) >= 1:
            return "→ DEVELOPING: Entry-level eligible. Support continued growth."
        
        return "? NO DATA: Insufficient L2 metrics for positioning."
    
    def _generate_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate aggregate summary statistics."""
        valid_results = [r for r in results if "error" not in r]
        
        if not valid_results:
            return {"status": "NO_VALID_RESULTS"}
        
        avg_base_score = sum(r["base_positioning"]["absolute_score"] for r in valid_results) / len(valid_results)
        avg_adjusted_score = sum(r["adjusted_positioning"]["absolute_score"] for r in valid_results) / len(valid_results)
        
        gaming_count = sum(1 for r in valid_results if "HIGH_RISK" in r.get("gaming_profile", ""))
        
        return {
            "total_candidates": len(valid_results),
            "avg_base_score": round(avg_base_score, 2),
            "avg_adjusted_score": round(avg_adjusted_score, 2),
            "avg_outcomes_passed": round(
                sum(int(r["outcomes_passed"].split("/")[0]) for r in valid_results) / len(valid_results),
                1
            ),
            "gaming_risk_detected": gaming_count,
            "dampening_applied_count": sum(1 for r in valid_results if r.get("dampening_applied", False)),
        }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

def main():
    """Run complete positioning workflow."""
    
    print("=" * 80)
    print("CAREER POSITIONING WORKFLOW - BATCH EXAMPLE")
    print("=" * 80)
    print()
    
    workflow = CareerPositioningWorkflow()
    
    # Example candidate cohort
    candidates = [
        {
            "id": "EMP001",
            "name": "Alice (Balanced Professional)",
            "deliverables_shipped": 24,
            "ip_assets_total": 5,
            "ritual_consistency": 0.85,
            "framework_use_counts": {"react": 15, "postgres": 8, "graphql": 5, "docker": 12},
            "total_complexity_score": 78.5,
            "unique_technologies": 4,
            "bugs_fixed": 12,
            "code_review_quality_score": 0.82,
            "mentoring_sessions": 6,
            "peer_feedback_score": 0.79,
        },
        {
            "id": "EMP002",
            "name": "Bob (High-Volume Gamer)",
            "deliverables_shipped": 80,
            "ip_assets_total": 1,
            "ritual_consistency": 0.95,
            "framework_use_counts": {"react": 50},
            "total_complexity_score": 15.0,
            "unique_technologies": 1,
            "bugs_fixed": 2,
            "code_review_quality_score": 0.35,
            "mentoring_sessions": 0,
            "peer_feedback_score": 0.40,
        },
        {
            "id": "EMP003",
            "name": "Charlie (Quality-Focused)",
            "deliverables_shipped": 18,
            "ip_assets_total": 8,
            "ritual_consistency": 0.92,
            "framework_use_counts": {"react": 10, "postgres": 8, "graphql": 6, "kubernetes": 5, "aws": 7},
            "total_complexity_score": 95.0,
            "unique_technologies": 5,
            "bugs_fixed": 8,
            "code_review_quality_score": 0.92,
            "mentoring_sessions": 10,
            "peer_feedback_score": 0.89,
        },
        {
            "id": "EMP004",
            "name": "Diana (Sustainable High-Performer)",
            "deliverables_shipped": 45,
            "ip_assets_total": 7,
            "ritual_consistency": 0.88,
            "framework_use_counts": {"react": 20, "postgres": 15, "aws": 10},
            "total_complexity_score": 155.0,
            "unique_technologies": 3,
            "bugs_fixed": 15,
            "code_review_quality_score": 0.85,
            "mentoring_sessions": 8,
            "peer_feedback_score": 0.85,
        },
        {
            "id": "EMP005",
            "name": "Eve (Early Career)",
            "deliverables_shipped": 12,
            "ip_assets_total": 1,
            "ritual_consistency": 0.80,
            "framework_use_counts": {"react": 8},
            "total_complexity_score": 24.0,
            "unique_technologies": 1,
            "bugs_fixed": 3,
            "code_review_quality_score": 0.65,
            "mentoring_sessions": 1,
            "peer_feedback_score": 0.72,
        },
    ]
    
    # Run workflow with gamer-proof dampening enabled
    report = workflow.position_candidates(
        candidates,
        target_level=LevelName.SWE_3,
        apply_dampening=True
    )
    
    # Print summary
    print(f"Target Level: {report['target_level']}")
    print(f"Candidates Evaluated: {report['candidate_count']}")
    print()
    
    # Print detailed results
    print("POSITIONING RESULTS:")
    print("-" * 80)
    print()
    
    for result in report["results"]:
        if "error" in result:
            print(f"❌ {result['name']} (ID: {result['id']})")
            print(f"   ERROR: {result['error']}")
            print()
            continue
        
        base_score = result["base_positioning"]["absolute_score"]
        adj_score = result["adjusted_positioning"]["absolute_score"]
        reduction = base_score - adj_score
        
        print(f"✓ {result['name']} (ID: {result['id']})")
        print(f"  Base Score: {base_score:.2f}")
        if result["dampening_applied"]:
            print(f"  Adjusted Score: {adj_score:.2f} (penalty: {result['dampening_penalty']:.1%})")
        print(f"  Eligible Levels: {', '.join(result['eligible_levels'])}")
        print(f"  Outcomes Passed: {result['outcomes_passed']}")
        print(f"  Gaming Profile: {result['gaming_profile']}")
        print(f"  Recommendation: {result['recommendation']}")
        print()
    
    # Print summary statistics
    print("=" * 80)
    print("SUMMARY STATISTICS")
    print("=" * 80)
    print()
    
    summary = report["summary"]
    print(f"Total Candidates: {summary['total_candidates']}")
    print(f"Average Base Score: {summary['avg_base_score']:.2f}")
    print(f"Average Adjusted Score: {summary['avg_adjusted_score']:.2f}")
    print(f"Average Outcomes Passed: {summary['avg_outcomes_passed']:.1f}/10")
    print(f"Gaming Risk Detected: {summary['gaming_risk_detected']}")
    print(f"Dampening Applied: {summary['dampening_applied_count']}")
    print()
    
    # Save report to JSON
    report_json = json.dumps(report, indent=2)
    print("FULL REPORT (JSON):")
    print(report_json[:500] + "...")
    print()
    
    print("=" * 80)
    print("WORKFLOW COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()
