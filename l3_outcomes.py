"""
ATOMIC L3 OUTCOMES: Provable, Binary/Numeric, Gamer-Resistant

Each outcome:
1. Must be derivable ONLY from L2 counts
2. Must have a mathematical threshold (no subjective judgment)
3. Must include a gamer counter-measure
4. Must be binary or numeric

NO FLUFF. Every outcome prevents at least one common gaming pattern.
"""

from dataclasses import dataclass
from typing import Dict, Any, Callable
from enum import Enum


class OutcomeType(str, Enum):
    """Outcome result types."""
    BINARY = "binary"  # True/False
    NUMERIC = "numeric"  # Float or Int


@dataclass
class L3Outcome:
    """
    Atomic outcome definition.
    
    Attributes:
        id: Unique identifier (O1-O10)
        name: Human-readable outcome name
        type: OutcomeType (binary or numeric)
        l2_inputs: List of L2 metrics used
        trigger_logic: String describing the mathematical condition
        trigger_formula: Callable that evaluates the condition
        gaming_counter: String explaining how this gates gaming
        threshold_value: The actual threshold for gamer-resistance
    """
    id: str
    name: str
    type: OutcomeType
    l2_inputs: list[str]
    trigger_logic: str
    trigger_formula: Callable[[Dict[str, Any]], bool | float]
    gaming_counter: str
    threshold_value: float | int


# ============================================================================
# OUTCOME DEFINITIONS
# ============================================================================

L3_OUTCOMES = [
    L3Outcome(
        id="O1",
        name="Meaningful Contribution Density",
        type=OutcomeType.BINARY,
        l2_inputs=["deliverables_shipped", "ip_assets_total", "bugs_fixed"],
        trigger_logic=(
            "TRUE if: (deliverables_shipped > 0 AND ip_assets_total >= 2) "
            "OR (bugs_fixed >= deliverables_shipped * 0.33)"
        ),
        trigger_formula=lambda data: (
            (data.get("deliverables_shipped", 0) > 0 and data.get("ip_assets_total", 0) >= 2)
            or (data.get("bugs_fixed", 0) >= data.get("deliverables_shipped", 1) * 0.33)
        ),
        gaming_counter=(
            "Prevents: Shipping 100 no-value features. Requires either creating "
            "IP (proves thinking beyond trivial PRs) OR substantive bug fixing "
            "(shows problem-solving, not task volume). Gamers avoid bug-fixing "
            "because it's complex and unscalable."
        ),
        threshold_value=2,
    ),
    
    L3Outcome(
        id="O2",
        name="Technical Depth Achievement",
        type=OutcomeType.NUMERIC,
        l2_inputs=["total_complexity_score", "unique_technologies"],
        trigger_logic=(
            "Numeric: total_complexity_score / (unique_technologies + 1). "
            "Threshold > 8.0 indicates deep work, not breadth-chasing."
        ),
        trigger_formula=lambda data: (
            data.get("total_complexity_score", 0) / 
            max(data.get("unique_technologies", 0) + 1, 1)
        ),
        gaming_counter=(
            "Prevents: Shallow poly-glot surfing (used 10 frameworks but zero depth). "
            "Gamers can accumulate framework counts cheaply; this metric penalizes "
            "them by dividing complexity by breadth. High breadth with low complexity "
            "scores near zero. Requires either depth OR narrow focus."
        ),
        threshold_value=8.0,
    ),
    
    L3Outcome(
        id="O3",
        name="Quality-Over-Quantity Review Presence",
        type=OutcomeType.BINARY,
        l2_inputs=["code_review_quality_score", "mentoring_sessions"],
        trigger_logic=(
            "TRUE if: code_review_quality_score >= 0.75 "
            "AND mentoring_sessions >= 4"
        ),
        trigger_formula=lambda data: (
            data.get("code_review_quality_score", 0) >= 0.75
            and data.get("mentoring_sessions", 0) >= 4
        ),
        gaming_counter=(
            "Prevents: Attending every meeting but doing nothing valuable. "
            "Requires BOTH high-quality code reviews (peers verify quality) AND "
            "mentoring sessions (actual guidance given, not just presence). "
            "Combines social proof (mentoring) with measurable output (review quality)."
        ),
        threshold_value=4,
    ),
    
    L3Outcome(
        id="O4",
        name="Consistency Without Burnout",
        type=OutcomeType.NUMERIC,
        l2_inputs=["ritual_consistency", "deliverables_shipped"],
        trigger_logic=(
            "Numeric: (ritual_consistency * 100) / (deliverables_shipped / 20 + 1). "
            "Values > 15 = consistent, not overworked. "
            "High ratio = consistency despite reasonable volume."
        ),
        trigger_formula=lambda data: (
            (data.get("ritual_consistency", 0) * 100) / 
            max(data.get("deliverables_shipped", 1) / 20 + 1, 1)
        ),
        gaming_counter=(
            "Prevents: Burnout-faking (high volume, perfect attendance, but no substance). "
            "Also prevents slacking (low volume, high attendance). "
            "Normalizes deliverables-per-ritual. "
            "Expects sustainable pace: good attendance + reasonable output, "
            "not extremes in either direction."
        ),
        threshold_value=15,
    ),
    
    L3Outcome(
        id="O5",
        name="Complex Bug Resolution Bias",
        type=OutcomeType.BINARY,
        l2_inputs=["bugs_fixed", "deliverables_shipped"],
        trigger_logic=(
            "TRUE if: bugs_fixed > 0 AND (bugs_fixed / max(deliverables_shipped, 1)) >= 0.25"
        ),
        trigger_formula=lambda data: (
            data.get("bugs_fixed", 0) > 0
            and (data.get("bugs_fixed", 0) / max(data.get("deliverables_shipped", 1), 1)) >= 0.25
        ),
        gaming_counter=(
            "Prevents: Pure feature-chasing (feature factories). "
            "Requires meaningful bug resolution relative to feature volume. "
            "1:4 ratio minimum (1 bug per 4 features). "
            "Gamers avoid bugs because they're hard to quantity-game; "
            "this forces engagement with system reliability."
        ),
        threshold_value=0.25,
    ),
    
    L3Outcome(
        id="O6",
        name="Framework Specialization (Anti-Resume-Stuffing)",
        type=OutcomeType.NUMERIC,
        l2_inputs=["framework_use_counts"],
        trigger_logic=(
            "Numeric: (max_framework_count) / (sum_all_framework_counts + 1). "
            "High specialization = 0.5+ (specialist). "
            "Low specialization = 0.2- (jack-of-all-trades)."
        ),
        trigger_formula=lambda data: (
            max(data.get("framework_use_counts", {}).values() or [0], default=0) 
            / max(sum(data.get("framework_use_counts", {}).values() or []), 1)
        ),
        gaming_counter=(
            "Prevents: Resume-stuffing (1 hour in 10 frameworks). "
            "Specialization ratio shows depth-of-use. "
            "A 0.7 ratio means 70% of framework usage is concentrated in one tool; "
            "0.2 means spread thin. Gamers resort to shallow multi-tool claims; "
            "this metric exposes them."
        ),
        threshold_value=0.5,
    ),
    
    L3Outcome(
        id="O7",
        name="Peer Validation Score",
        type=OutcomeType.BINARY,
        l2_inputs=["peer_feedback_score", "code_review_quality_score"],
        trigger_logic=(
            "TRUE if: peer_feedback_score >= 0.75 "
            "AND code_review_quality_score >= 0.70 "
            "(requires alignment between peer perception and measurable output quality)"
        ),
        trigger_formula=lambda data: (
            data.get("peer_feedback_score", 0) >= 0.75
            and data.get("code_review_quality_score", 0) >= 0.70
        ),
        gaming_counter=(
            "Prevents: Popularity gaming (charming but no output). "
            "Requires BOTH high peer feedback AND demonstrated review quality. "
            "Peers can't give high scores if the person's code reviews are mediocre; "
            "alignment enforces authenticity."
        ),
        threshold_value=0.75,
    ),
    
    L3Outcome(
        id="O8",
        name="Innovation-to-Execution Ratio",
        type=OutcomeType.NUMERIC,
        l2_inputs=["ip_assets_total", "deliverables_shipped"],
        trigger_logic=(
            "Numeric: (ip_assets_total + 1) / (deliverables_shipped + 1). "
            "Ratio > 0.15 indicates innovation-focused work. "
            "Ratio < 0.05 indicates pure execution (commodity work)."
        ),
        trigger_formula=lambda data: (
            (data.get("ip_assets_total", 0) + 1) / 
            (data.get("deliverables_shipped", 0) + 1)
        ),
        gaming_counter=(
            "Prevents: Feature treadmill (1000 trivial features, zero innovation). "
            "Tracks ownership of IP assets (patents, frameworks, tools, algorithms). "
            "Gamers avoid IP creation because it requires original thinking and "
            "is harder to fake/duplicate."
        ),
        threshold_value=0.15,
    ),
    
    L3Outcome(
        id="O9",
        name="Knowledge Transfer Depth",
        type=OutcomeType.NUMERIC,
        l2_inputs=["mentoring_sessions", "code_review_quality_score"],
        trigger_logic=(
            "Numeric: mentoring_sessions * code_review_quality_score. "
            "Score > 6.0 indicates person teaching AND quality-focused. "
            "Score < 1.0 indicates minimal knowledge transfer."
        ),
        trigger_formula=lambda data: (
            data.get("mentoring_sessions", 0) * data.get("code_review_quality_score", 0)
        ),
        gaming_counter=(
            "Prevents: Hoarding knowledge. Gamers avoid teaching because it "
            "exposes weak understanding. By combining mentoring volume with "
            "review quality (proxy for teaching credibility), this ensures "
            "teaching is substantive, not performative."
        ),
        threshold_value=6.0,
    ),
    
    L3Outcome(
        id="O10",
        name="Sustainable Growth Coefficient",
        type=OutcomeType.NUMERIC,
        l2_inputs=["ritual_consistency", "unique_technologies", "bugs_fixed", "peer_feedback_score"],
        trigger_logic=(
            "Numeric: (ritual_consistency * 0.3) + (unique_technologies / 10 * 0.2) "
            "+ ((bugs_fixed / max(1, bugs_fixed + 1)) * 0.25) + (peer_feedback_score * 0.25). "
            "Score >= 0.65 indicates sustainable, holistic growth. "
            "Score < 0.40 indicates brittle or unsustainable trajectory."
        ),
        trigger_formula=lambda data: (
            (data.get("ritual_consistency", 0) * 0.3) +
            (min(data.get("unique_technologies", 0), 10) / 10 * 0.2) +
            ((data.get("bugs_fixed", 0) / max(1, data.get("bugs_fixed", 0) + 1)) * 0.25) +
            (data.get("peer_feedback_score", 0) * 0.25)
        ),
        gaming_counter=(
            "Prevents: Volatility and burnout spirals. Gamers either spike "
            "(unsustainable) or tank (unreliable). This composite metric rewards "
            "consistency, learning, problem-solving, and peer respect. "
            "Hard to game because all 4 pillars must be satisfied; "
            "faking one exposes weakness in others."
        ),
        threshold_value=0.65,
    ),
]


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def evaluate_all_outcomes(l2_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Evaluate all L3 outcomes for a candidate.
    
    Args:
        l2_data: Dictionary of L2 metrics
        
    Returns:
        Dictionary of outcome results
    """
    results = {}
    
    for outcome in L3_OUTCOMES:
        try:
            result = outcome.trigger_formula(l2_data)
            results[outcome.id] = {
                "name": outcome.name,
                "type": outcome.type.value,
                "result": result,
                "threshold": outcome.threshold_value,
                "passed": (
                    result if outcome.type == OutcomeType.BINARY
                    else result >= outcome.threshold_value
                ),
            }
        except Exception as e:
            results[outcome.id] = {
                "name": outcome.name,
                "error": str(e),
                "result": None,
            }
    
    return results


def get_outcome_by_id(outcome_id: str) -> L3Outcome:
    """Retrieve a single outcome by ID."""
    for outcome in L3_OUTCOMES:
        if outcome.id == outcome_id:
            return outcome
    raise ValueError(f"Outcome {outcome_id} not found")


def list_all_outcomes() -> list[Dict[str, Any]]:
    """
    Return all outcomes as a serializable list.
    """
    return [
        {
            "id": outcome.id,
            "name": outcome.name,
            "type": outcome.type.value,
            "l2_inputs": outcome.l2_inputs,
            "trigger_logic": outcome.trigger_logic,
            "gaming_counter": outcome.gaming_counter,
            "threshold_value": outcome.threshold_value,
        }
        for outcome in L3_OUTCOMES
    ]


# ============================================================================
# EXAMPLE EVALUATION
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("L3 ATOMIC OUTCOMES - DEFINITION & EVALUATION")
    print("=" * 80)
    print()
    
    # Print all outcome definitions
    print("ALL 10 OUTCOMES:")
    print()
    for outcome in L3_OUTCOMES:
        print(f"{outcome.id}: {outcome.name}")
        print(f"   Type: {outcome.type.value}")
        print(f"   L2 Inputs: {', '.join(outcome.l2_inputs)}")
        print(f"   Trigger: {outcome.trigger_logic}")
        print(f"   Gamer Counter: {outcome.gaming_counter}")
        print()
    
    print("=" * 80)
    print("OUTCOME EVALUATION - EXAMPLE CANDIDATE")
    print("=" * 80)
    print()
    
    # Example L2 data (same as in l3_positioning_engine.py)
    example_l2 = {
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
    }
    
    print("L2 Input Data:")
    for key, val in example_l2.items():
        print(f"  {key}: {val}")
    print()
    
    results = evaluate_all_outcomes(example_l2)
    
    print("OUTCOME RESULTS:")
    print()
    passed_count = 0
    for outcome_id in sorted(results.keys()):
        result = results[outcome_id]
        if "error" in result:
            print(f"{outcome_id}: ERROR - {result['error']}")
        else:
            passed = result["passed"]
            passed_count += 1 if passed else 0
            status = "✓ PASS" if passed else "✗ FAIL"
            
            if result["type"] == "binary":
                print(f"{outcome_id}: {status}")
                print(f"   Name: {result['name']}")
                print(f"   Result: {result['result']}")
            else:
                print(f"{outcome_id}: {result['name']}")
                print(f"   Result: {result['result']:.2f} (threshold: {result['threshold']}) - {status}")
        print()
    
    print(f"Summary: {passed_count}/10 outcomes achieved")
    print()
    
    # Evaluate gamer candidate
    print("=" * 80)
    print("GAMER CANDIDATE EVALUATION")
    print("=" * 80)
    print()
    
    gamer_l2 = {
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
    }
    
    print("Gamer L2 Data:")
    for key, val in gamer_l2.items():
        print(f"  {key}: {val}")
    print()
    
    gamer_results = evaluate_all_outcomes(gamer_l2)
    gamer_passed = sum(1 for r in gamer_results.values() if r.get("passed", False))
    
    print(f"Gamer Summary: {gamer_passed}/10 outcomes achieved")
    print()
    
    print("Comparison:")
    print(f"  Strong Candidate: {passed_count}/10")
    print(f"  Gamer Candidate: {gamer_passed}/10")
    print()
    print("Gamer candidate fails on depth (O2), quality reviews (O3, O7, O9),")
    print("innovation (O8), and sustainability (O10), despite high volume.")
    print("These outcomes successfully resist gaming.")
