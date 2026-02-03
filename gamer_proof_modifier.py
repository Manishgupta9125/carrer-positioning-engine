"""
GAMER-PROOF SCORING MODIFICATION: The Velocity Decay Dampener

PROBLEM STATEMENT:
Base model vulnerability: High volume + low complexity + low quality can 
still accumulate score by simply shipping more.

SOLUTION: Non-linear dampening that penalizes quantity-over-quality without 
eliminating credit for legitimate high productivity.

KEY INSIGHT:
Velocity without depth compounds mediocrity. This module introduces a 
"complexity coefficient" that reduces raw experience score based on 
complexity-per-delivery ratio, preventing gaming through volume alone.
"""

from dataclasses import dataclass
from typing import Dict, Any, Tuple
import math


@dataclass
class GamerProofParameters:
    """Configuration for gamer-resistant scoring."""
    
    # Volume thresholds (at what point do we apply dampening?)
    volume_threshold: int = 30  # If deliverables >= 30, start applying decay
    
    # Quality floor (below this, penalize harder)
    min_complexity_per_delivery: float = 2.0  # Expected complexity per deliverable
    
    # Decay curve sharpness (higher = sharper penalty)
    decay_exponent: float = 1.5
    
    # Maximum penalty (never reduce score by more than this)
    max_penalty_ratio: float = 0.40  # Can reduce by at most 40%
    
    def validate(self) -> None:
        """Ensure parameters are sensible."""
        if self.volume_threshold < 1:
            raise ValueError("volume_threshold must be >= 1")
        if self.min_complexity_per_delivery < 0.1:
            raise ValueError("min_complexity_per_delivery must be >= 0.1")
        if not (0 < self.decay_exponent <= 3.0):
            raise ValueError("decay_exponent must be in (0, 3.0]")
        if not (0 < self.max_penalty_ratio < 1.0):
            raise ValueError("max_penalty_ratio must be in (0, 1.0)")


class VelocityDecayDampener:
    """
    Implements the Velocity Decay Dampener for gamer-resistant scoring.
    
    FORMULA:
    
    1. Calculate base experience score (unchanged):
       BaseExperienceScore = (deliverables * 0.6 + bugs_fixed * 0.2 + ip_assets * 0.2) / required
    
    2. Calculate complexity ratio:
       ComplexityRatio = total_complexity_score / (deliverables_shipped + 1)
    
    3. Calculate dampening factor (non-linear):
       IF deliverables >= volume_threshold:
           deficit = max_complexity_per_delivery - ComplexityRatio
           dampening = (deficit / max_complexity_per_delivery) ^ decay_exponent
           penalty = min(dampening, max_penalty_ratio)
       ELSE:
           penalty = 0 (no dampening for low-volume work)
    
    4. Apply penalty:
       DampendExperienceScore = BaseExperienceScore * (1 - penalty)
    
    WHY THIS WORKS:
    - High volume (30+) triggers evaluation
    - Complexity deficit is calculated (how far below expected?)
    - Deficit is raised to power (exponent) for sharp penalties
    - Penalty is capped to prevent over-correction
    - Low-quality high-volume scores drop significantly
    - Legitimate high-complexity work is unaffected
    """
    
    def __init__(self, params: GamerProofParameters = None):
        """
        Initialize dampener with parameters.
        
        Args:
            params: GamerProofParameters (uses defaults if None)
        """
        self.params = params or GamerProofParameters()
        self.params.validate()
    
    def calculate_complexity_ratio(
        self,
        total_complexity_score: float,
        deliverables_shipped: int
    ) -> float:
        """
        Calculate average complexity per deliverable.
        
        Args:
            total_complexity_score: Sum of complexity scores
            deliverables_shipped: Number of deliverables
            
        Returns:
            Complexity per deliverable (float)
        """
        if deliverables_shipped == 0:
            return 0.0
        return total_complexity_score / deliverables_shipped
    
    def calculate_dampening_factor(
        self,
        complexity_ratio: float,
        deliverables_shipped: int
    ) -> float:
        """
        Calculate the dampening penalty based on volume and complexity.
        
        Core anti-gaming logic:
        - Only activates for high-volume work (threshold)
        - Penalizes complexity deficit non-linearly
        - Prevents straight high-volume gaming
        
        Args:
            complexity_ratio: Complexity per deliverable
            deliverables_shipped: Number of deliverables
            
        Returns:
            Penalty ratio in [0, max_penalty_ratio]
        """
        # No dampening for low-volume work
        if deliverables_shipped < self.params.volume_threshold:
            return 0.0
        
        # Calculate deficit from expected complexity
        deficit = self.params.min_complexity_per_delivery - complexity_ratio
        
        # If complexity exceeds expectation, no penalty
        if deficit <= 0:
            return 0.0
        
        # Non-linear penalty based on deficit
        # deficit_ratio: how much are we missing as a fraction of expected?
        deficit_ratio = deficit / self.params.min_complexity_per_delivery
        
        # Apply exponential penalty (sharper curve)
        raw_penalty = math.pow(deficit_ratio, self.params.decay_exponent)
        
        # Cap the penalty
        penalty = min(raw_penalty, self.params.max_penalty_ratio)
        
        return penalty
    
    def apply_dampening(
        self,
        base_experience_score: float,
        total_complexity_score: float,
        deliverables_shipped: int
    ) -> Tuple[float, Dict[str, float]]:
        """
        Apply gamer-resistant dampening to experience score.
        
        Args:
            base_experience_score: Raw experience score from base formula
            total_complexity_score: Sum of complexity scores
            deliverables_shipped: Number of deliverables
            
        Returns:
            Tuple of (dampened_score, intermediate_values_dict)
        """
        complexity_ratio = self.calculate_complexity_ratio(
            total_complexity_score,
            deliverables_shipped
        )
        
        penalty = self.calculate_dampening_factor(
            complexity_ratio,
            deliverables_shipped
        )
        
        dampened_score = base_experience_score * (1.0 - penalty)
        
        # Cap result at 1.0
        dampened_score = min(dampened_score, 1.0)
        
        intermediate = {
            "base_experience_score": base_experience_score,
            "complexity_ratio": complexity_ratio,
            "min_expected_complexity": self.params.min_complexity_per_delivery,
            "volume_threshold": self.params.volume_threshold,
            "dampening_triggered": deliverables_shipped >= self.params.volume_threshold,
            "penalty_ratio": penalty,
            "dampened_experience_score": dampened_score,
            "reduction": base_experience_score - dampened_score,
        }
        
        return dampened_score, intermediate
    
    def analyze_gaming_profile(
        self,
        total_complexity_score: float,
        deliverables_shipped: int,
        code_review_quality_score: float
    ) -> str:
        """
        Provide qualitative gaming risk assessment.
        
        Args:
            total_complexity_score: Sum of complexity scores
            deliverables_shipped: Number of deliverables
            code_review_quality_score: Quality score [0, 1.0]
            
        Returns:
            Risk profile string
        """
        complexity_ratio = self.calculate_complexity_ratio(
            total_complexity_score,
            deliverables_shipped
        )
        
        if deliverables_shipped < self.params.volume_threshold:
            return "LOW_VOLUME: No dampening applied. Monitor for growth."
        
        penalty = self.calculate_dampening_factor(complexity_ratio, deliverables_shipped)
        
        if penalty == 0:
            return "QUALITY_VOLUME: High volume AND high complexity. No gaming detected."
        
        if penalty >= self.params.max_penalty_ratio * 0.8:
            if code_review_quality_score < 0.5:
                return "HIGH_RISK: Volume without depth AND low review quality. Clear gaming signature."
            else:
                return "MEDIUM_RISK: Volume without depth, but quality reviews suggest intent is honest."
        
        return "LOW_RISK: Some complexity deficit, but penalty is mild. Likely legitimate pace variance."


# ============================================================================
# WORKED EXAMPLES
# ============================================================================

def example_1_legitimate_high_volume():
    """
    Candidate ships 50 features with high complexity (avg 3.2 per feature).
    Expected to pass dampening without penalty.
    """
    print("=" * 80)
    print("EXAMPLE 1: Legitimate High Volume")
    print("=" * 80)
    print()
    
    dampener = VelocityDecayDampener()
    
    deliverables = 50
    total_complexity = 160.0  # 50 * 3.2 avg
    base_exp_score = 0.85
    code_review_quality = 0.88
    
    print(f"Deliverables: {deliverables}")
    print(f"Total Complexity Score: {total_complexity}")
    print(f"Complexity Ratio: {total_complexity / deliverables:.2f} per delivery")
    print(f"Base Experience Score: {base_exp_score}")
    print()
    
    dampened, intermediate = dampener.apply_dampening(
        base_exp_score,
        total_complexity,
        deliverables
    )
    
    print(f"Dampening Triggered: {intermediate['dampening_triggered']}")
    print(f"Penalty Ratio: {intermediate['penalty_ratio']:.4f}")
    print(f"Final Experience Score: {dampened:.3f}")
    print()
    
    profile = dampener.analyze_gaming_profile(
        total_complexity,
        deliverables,
        code_review_quality
    )
    print(f"Gaming Profile: {profile}")
    print()


def example_2_gamer_high_volume_low_quality():
    """
    Candidate ships 50 features with low complexity (avg 0.8 per feature).
    Expected to receive significant penalty.
    """
    print("=" * 80)
    print("EXAMPLE 2: Gaming Attempt (High Volume, Low Complexity)")
    print("=" * 80)
    print()
    
    dampener = VelocityDecayDampener()
    
    deliverables = 50
    total_complexity = 40.0  # 50 * 0.8 avg (LOW!)
    base_exp_score = 0.90
    code_review_quality = 0.35
    
    print(f"Deliverables: {deliverables}")
    print(f"Total Complexity Score: {total_complexity}")
    print(f"Complexity Ratio: {total_complexity / deliverables:.2f} per delivery (EXPECTED: 2.0+)")
    print(f"Base Experience Score: {base_exp_score}")
    print()
    
    dampened, intermediate = dampener.apply_dampening(
        base_exp_score,
        total_complexity,
        deliverables
    )
    
    print(f"Dampening Triggered: {intermediate['dampening_triggered']}")
    print(f"Penalty Ratio: {intermediate['penalty_ratio']:.4f} ({intermediate['penalty_ratio']*100:.1f}%)")
    print(f"Base Experience Score: {base_exp_score:.3f}")
    print(f"Final Experience Score: {dampened:.3f}")
    print(f"Score Reduction: {intermediate['reduction']:.3f}")
    print()
    
    profile = dampener.analyze_gaming_profile(
        total_complexity,
        deliverables,
        code_review_quality
    )
    print(f"Gaming Profile: {profile}")
    print()


def example_3_threshold_boundary():
    """
    Candidate at threshold (30 deliverables) with marginal complexity.
    Shows dampening activation boundary.
    """
    print("=" * 80)
    print("EXAMPLE 3: Threshold Boundary (30 Deliverables)")
    print("=" * 80)
    print()
    
    dampener = VelocityDecayDampener()
    
    deliverables = 30
    total_complexity = 45.0  # 30 * 1.5 avg (marginal)
    base_exp_score = 0.75
    code_review_quality = 0.60
    
    print(f"Deliverables: {deliverables} (AT THRESHOLD)")
    print(f"Total Complexity Score: {total_complexity}")
    print(f"Complexity Ratio: {total_complexity / deliverables:.2f} per delivery")
    print(f"Base Experience Score: {base_exp_score}")
    print()
    
    dampened, intermediate = dampener.apply_dampening(
        base_exp_score,
        total_complexity,
        deliverables
    )
    
    print(f"Dampening Triggered: {intermediate['dampening_triggered']}")
    print(f"Penalty Ratio: {intermediate['penalty_ratio']:.4f}")
    print(f"Final Experience Score: {dampened:.3f}")
    print()
    
    profile = dampener.analyze_gaming_profile(
        total_complexity,
        deliverables,
        code_review_quality
    )
    print(f"Gaming Profile: {profile}")
    print()


def example_4_low_volume():
    """
    Candidate with low volume. Dampening should not apply.
    """
    print("=" * 80)
    print("EXAMPLE 4: Low Volume (Below Threshold)")
    print("=" * 80)
    print()
    
    dampener = VelocityDecayDampener()
    
    deliverables = 15
    total_complexity = 12.0  # 15 * 0.8 (low complexity, but low volume)
    base_exp_score = 0.60
    code_review_quality = 0.70
    
    print(f"Deliverables: {deliverables} (BELOW THRESHOLD of 30)")
    print(f"Total Complexity Score: {total_complexity}")
    print(f"Complexity Ratio: {total_complexity / deliverables:.2f} per delivery")
    print(f"Base Experience Score: {base_exp_score}")
    print()
    
    dampened, intermediate = dampener.apply_dampening(
        base_exp_score,
        total_complexity,
        deliverables
    )
    
    print(f"Dampening Triggered: {intermediate['dampening_triggered']}")
    print(f"Penalty Ratio: {intermediate['penalty_ratio']:.4f}")
    print(f"Final Experience Score: {dampened:.3f} (UNCHANGED)")
    print()
    
    profile = dampener.analyze_gaming_profile(
        total_complexity,
        deliverables,
        code_review_quality
    )
    print(f"Gaming Profile: {profile}")
    print()


# ============================================================================
# COMPARATIVE ANALYSIS: Base vs. Gamer-Proof
# ============================================================================

def compare_scoring_models():
    """
    Show how base model vs. gamer-proof model scores the same candidates.
    """
    print("=" * 80)
    print("COMPARATIVE ANALYSIS: Base Model vs. Gamer-Proof Model")
    print("=" * 80)
    print()
    
    dampener = VelocityDecayDampener()
    
    candidates = [
        {
            "name": "Balanced Professional",
            "deliverables": 24,
            "complexity": 78.5,
            "base_exp": 0.78,
            "review_quality": 0.82,
        },
        {
            "name": "High-Volume Gamer",
            "deliverables": 80,
            "complexity": 15.0,
            "base_exp": 0.92,
            "review_quality": 0.35,
        },
        {
            "name": "Quality-Focused Developer",
            "deliverables": 18,
            "complexity": 95.0,
            "base_exp": 0.85,
            "review_quality": 0.90,
        },
        {
            "name": "Sustainable High-Performer",
            "deliverables": 45,
            "complexity": 155.0,
            "base_exp": 0.88,
            "review_quality": 0.85,
        },
    ]
    
    print(f"{'Candidate':<30} {'Base Score':<15} {'Dampened':<15} {'Reduction':<15} {'Profile':<30}")
    print("-" * 105)
    
    for candidate in candidates:
        dampened, intermediate = dampener.apply_dampening(
            candidate["base_exp"],
            candidate["complexity"],
            candidate["deliverables"]
        )
        
        profile = dampener.analyze_gaming_profile(
            candidate["complexity"],
            candidate["deliverables"],
            candidate["review_quality"]
        )
        
        reduction = candidate["base_exp"] - dampened
        
        print(
            f"{candidate['name']:<30} "
            f"{candidate['base_exp']:<15.3f} "
            f"{dampened:<15.3f} "
            f"{reduction:<15.3f} "
            f"{profile:<30}"
        )
    
    print()


if __name__ == "__main__":
    example_1_legitimate_high_volume()
    example_2_gamer_high_volume_low_quality()
    example_3_threshold_boundary()
    example_4_low_volume()
    compare_scoring_models()
    
    print("=" * 80)
    print("KEY INSIGHTS")
    print("=" * 80)
    print()
    print("1. THRESHOLD-BASED ACTIVATION:")
    print("   - Dampening only applies to high-volume work (30+ deliverables)")
    print("   - Legitimate early-career work is unaffected")
    print()
    print("2. COMPLEXITY-DRIVEN PENALTIES:")
    print("   - Penalty is proportional to complexity deficit")
    print("   - High complexity + high volume = no penalty (legitimate work)")
    print("   - Low complexity + high volume = significant penalty (gaming)")
    print()
    print("3. NON-LINEAR DAMPENING:")
    print("   - Exponent of 1.5 creates sharp penalty curve")
    print("   - Prevents incremental gaming (adding a few trivial features)")
    print("   - Gamers must either do quality work or accept low scores")
    print()
    print("4. CAPPED PENALTIES:")
    print("   - Maximum penalty of 40% prevents over-correction")
    print("   - Even worst gaming doesn't completely erase credit")
    print()
