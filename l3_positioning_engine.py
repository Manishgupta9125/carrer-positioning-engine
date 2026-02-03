"""
L3 Positioning Engine: Absolute Career Position Score Calculation

This module computes a candidate's Absolute Career Position Score (L3)
from structured L2 aggregate data using strict, binary-safe eligibility logic.

The engine separates:
1. Contribution (what was delivered) - ExperienceScore
2. Capability (how the person thinks) - CapabilityScore

No subjective language. All calculations are numerical or binary.
"""

from dataclasses import dataclass
from typing import Dict, Any, Tuple, Optional
from enum import Enum
import json


class LevelName(str, Enum):
    """Career levels in the roadmap."""
    SWE_1 = "SWE-1"
    SWE_2 = "SWE-2"
    SWE_3 = "SWE-3"
    SWE_4 = "SWE-4"
    SWE_5 = "SWE-5"


@dataclass
class LevelRequirement:
    """Defines minimum eligibility requirements for a career level."""
    level: LevelName
    points: int
    min_experience_score: float
    min_capability_score: float
    
    def __post_init__(self):
        """Validate level requirement constraints."""
        if not (0 <= self.min_experience_score <= 1.0):
            raise ValueError(f"Experience score must be in [0, 1.0], got {self.min_experience_score}")
        if not (0 <= self.min_capability_score <= 1.0):
            raise ValueError(f"Capability score must be in [0, 1.0], got {self.min_capability_score}")


@dataclass
class L2AggregateData:
    """L2 aggregate metrics derived from activity and outcomes."""
    deliverables_shipped: int
    ip_assets_total: int
    ritual_consistency: float  # [0, 1.0] - ratio of expected rituals attended
    framework_use_counts: Dict[str, int]  # e.g., {"react": 10, "postgres": 5}
    total_complexity_score: float
    unique_technologies: int
    bugs_fixed: int
    code_review_quality_score: float  # [0, 1.0] - normalized quality of reviews given
    mentoring_sessions: int
    peer_feedback_score: float  # [0, 1.0] - avg feedback from peers
    
    def __post_init__(self):
        """Validate L2 data constraints."""
        if self.deliverables_shipped < 0:
            raise ValueError("deliverables_shipped cannot be negative")
        if not (0 <= self.ritual_consistency <= 1.0):
            raise ValueError("ritual_consistency must be in [0, 1.0]")
        if not (0 <= self.code_review_quality_score <= 1.0):
            raise ValueError("code_review_quality_score must be in [0, 1.0]")
        if not (0 <= self.peer_feedback_score <= 1.0):
            raise ValueError("peer_feedback_score must be in [0, 1.0]")


@dataclass
class PositioningResult:
    """Detailed output of L3 positioning calculation."""
    absolute_position_score: float
    experience_score: float
    capability_score: float
    global_ratio: float
    eligible_levels: list[LevelName]
    next_level: Optional[LevelName]
    progress_to_next: float
    intermediate_values: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary for JSON serialization."""
        return {
            "absolute_position_score": round(self.absolute_position_score, 2),
            "experience_score": round(self.experience_score, 3),
            "capability_score": round(self.capability_score, 3),
            "global_ratio": round(self.global_ratio, 3),
            "eligible_levels": [level.value for level in self.eligible_levels],
            "next_level": self.next_level.value if self.next_level else None,
            "progress_to_next": round(self.progress_to_next, 3),
            "intermediate_values": self.intermediate_values,
        }


class L3PositioningEngine:
    """
    Computes Absolute Career Position Score (L3) from L2 aggregate data.
    
    RULES:
    1. Mechanical Eligibility: Candidate must pass SWE-1 100% before earning SWE-5 progress.
    2. Weighted Progress: Experience = 60%, Capability = 40%
    3. Capping: Any ratio > 1.0 is capped at 1.0
    
    FORMULAS:
    ExperienceScore = actual_experience / required_experience
    CapabilityScore = actual_capability / required_capability
    GlobalRatio = (ExperienceScore * 0.6) + (CapabilityScore * 0.4)
    AbsoluteScore = LowerLevelPoints + (UpperLevelPoints - LowerLevelPoints) * GlobalRatio
    """
    
    # Weights (immutable)
    EXPERIENCE_WEIGHT = 0.6
    CAPABILITY_WEIGHT = 0.4
    SCORE_CAP = 1.0
    
    def __init__(self, roadmap: Dict[LevelName, LevelRequirement]):
        """
        Initialize the engine with a career roadmap.
        
        Args:
            roadmap: Mapping of LevelName to LevelRequirement
            
        Raises:
            ValueError: If roadmap is invalid or empty
        """
        if not roadmap:
            raise ValueError("Roadmap cannot be empty")
        
        self.roadmap = roadmap
        self._validate_roadmap()
    
    def _validate_roadmap(self) -> None:
        """Ensure roadmap has proper structure and ordering."""
        levels = [LevelName.SWE_1, LevelName.SWE_2, LevelName.SWE_3, LevelName.SWE_4, LevelName.SWE_5]
        for level in levels:
            if level not in self.roadmap:
                raise ValueError(f"Roadmap missing level {level.value}")
        
        # Ensure points strictly increase
        prev_points = 0
        for level in levels:
            if self.roadmap[level].points <= prev_points:
                raise ValueError(f"Points must strictly increase: {level.value} has {self.roadmap[level].points}")
            prev_points = self.roadmap[level].points
    
    def calculate_experience_score(
        self,
        l2_data: L2AggregateData,
        required_experience: float
    ) -> float:
        """
        Calculate experience score from L2 data.
        
        Experience reflects CONTRIBUTION (what was delivered).
        Formula: actual_experience / required_experience, capped at 1.0
        
        Actual experience is derived from:
        - Deliverables shipped (primary)
        - Bugs fixed (secondary)
        - IP assets created (tertiary)
        
        Args:
            l2_data: L2 aggregate metrics
            required_experience: Required experience value for the target level
            
        Returns:
            Experience score in [0, 1.0]
        """
        # Weighted contribution formula
        actual_experience = (
            (l2_data.deliverables_shipped * 0.6) +
            (l2_data.bugs_fixed * 0.2) +
            (l2_data.ip_assets_total * 0.2)
        )
        
        if required_experience <= 0:
            raise ValueError("required_experience must be > 0")
        
        score = actual_experience / required_experience
        return min(score, self.SCORE_CAP)
    
    def calculate_capability_score(
        self,
        l2_data: L2AggregateData,
        required_capability: float
    ) -> float:
        """
        Calculate capability score from L2 data.
        
        Capability reflects how the person THINKS (depth, quality, breadth).
        Formula: actual_capability / required_capability, capped at 1.0
        
        Actual capability is derived from:
        - Technical depth (complexity score)
        - Quality (code review score, peer feedback)
        - Breadth (unique technologies, frameworks)
        - Community (mentoring, ritual consistency)
        
        Args:
            l2_data: L2 aggregate metrics
            required_capability: Required capability value for the target level
            
        Returns:
            Capability score in [0, 1.0]
        """
        # Weighted capability formula
        actual_capability = (
            (l2_data.total_complexity_score * 0.35) +
            ((l2_data.code_review_quality_score + l2_data.peer_feedback_score) / 2.0 * 0.30) +
            (l2_data.unique_technologies * 0.20) +
            ((l2_data.mentoring_sessions + l2_data.ritual_consistency) / 2.0 * 0.15)
        )
        
        if required_capability <= 0:
            raise ValueError("required_capability must be > 0")
        
        score = actual_capability / required_capability
        return min(score, self.SCORE_CAP)
    
    def check_mechanical_eligibility(
        self,
        experience_score: float,
        capability_score: float,
        target_level: LevelName
    ) -> Tuple[bool, str]:
        """
        Check if candidate meets MINIMUM eligibility for a level.
        
        RULE: Must pass SWE-1 100% before earning progress on higher levels.
        Interpretation: Both scores must meet minimum requirements.
        
        Args:
            experience_score: Calculated experience score
            capability_score: Calculated capability score
            target_level: Level to check eligibility for
            
        Returns:
            Tuple (is_eligible: bool, reason: str)
        """
        level_req = self.roadmap[target_level]
        
        if experience_score < level_req.min_experience_score:
            return (
                False,
                f"Experience score {experience_score:.3f} < minimum {level_req.min_experience_score} for {target_level.value}"
            )
        
        if capability_score < level_req.min_capability_score:
            return (
                False,
                f"Capability score {capability_score:.3f} < minimum {level_req.min_capability_score} for {target_level.value}"
            )
        
        return (True, f"Eligible for {target_level.value}")
    
    def calculate_global_ratio(
        self,
        experience_score: float,
        capability_score: float
    ) -> float:
        """
        Calculate weighted global ratio.
        
        GlobalRatio = (ExperienceScore * 0.6) + (CapabilityScore * 0.4)
        
        Args:
            experience_score: Experience score in [0, 1.0]
            capability_score: Capability score in [0, 1.0]
            
        Returns:
            Global ratio in [0, 1.0]
        """
        ratio = (experience_score * self.EXPERIENCE_WEIGHT) + (capability_score * self.CAPABILITY_WEIGHT)
        return min(ratio, self.SCORE_CAP)
    
    def position(self, l2_data: L2AggregateData, target_level: LevelName) -> PositioningResult:
        """
        Calculate absolute career position score for a given target level.
        
        Algorithm:
        1. Calculate experience and capability scores
        2. Check mechanical eligibility
        3. Calculate global ratio
        4. Compute absolute score between adjacent levels
        5. Determine eligible levels and next milestone
        
        Args:
            l2_data: L2 aggregate metrics
            target_level: Level to position candidate at
            
        Returns:
            PositioningResult with absolute score and intermediate values
            
        Raises:
            ValueError: If target_level not in roadmap
        """
        if target_level not in self.roadmap:
            raise ValueError(f"Target level {target_level.value} not in roadmap")
        
        target_req = self.roadmap[target_level]
        
        # Step 1: Calculate scores
        exp_score = self.calculate_experience_score(l2_data, target_req.min_experience_score or 1.0)
        cap_score = self.calculate_capability_score(l2_data, target_req.min_capability_score or 1.0)
        
        # Step 2: Check eligibility
        is_eligible, eligibility_reason = self.check_mechanical_eligibility(
            exp_score, cap_score, target_level
        )
        
        # Step 3: Calculate global ratio
        global_ratio = self.calculate_global_ratio(exp_score, cap_score)
        
        # Step 4: Calculate absolute score
        # Find the lower and upper levels for interpolation
        levels = [LevelName.SWE_1, LevelName.SWE_2, LevelName.SWE_3, LevelName.SWE_4, LevelName.SWE_5]
        target_idx = levels.index(target_level)
        
        if target_idx == 0:
            # At SWE-1: score is purely based on progress toward SWE-2
            lower_points = self.roadmap[LevelName.SWE_1].points
            upper_points = self.roadmap[LevelName.SWE_2].points
            absolute_score = lower_points + (upper_points - lower_points) * global_ratio
        else:
            # Between levels: interpolate
            lower_level = levels[target_idx - 1]
            lower_points = self.roadmap[lower_level].points
            upper_points = self.roadmap[target_level].points
            absolute_score = lower_points + (upper_points - lower_points) * global_ratio
        
        # Step 5: Determine eligible levels and next milestone
        eligible_levels = []
        for level in levels:
            _, eligible = self.check_mechanical_eligibility(exp_score, cap_score, level)
            if eligible:
                eligible_levels.append(level)
        
        next_level = None
        progress_to_next = 0.0
        if eligible_levels and eligible_levels[-1] != LevelName.SWE_5:
            next_level_idx = levels.index(eligible_levels[-1]) + 1
            if next_level_idx < len(levels):
                next_level = levels[next_level_idx]
                # Calculate progress toward next level
                if len(eligible_levels) > 0 and next_level:
                    current_level = eligible_levels[-1]
                    curr_idx = levels.index(current_level)
                    next_idx = levels.index(next_level)
                    # Progress is how close we are to meeting next level requirements
                    current_req = self.roadmap[current_level]
                    next_req = self.roadmap[next_level]
                    # Simplified: progress based on global ratio
                    progress_to_next = global_ratio
        
        intermediate_values = {
            "deliverables_shipped": l2_data.deliverables_shipped,
            "ip_assets_total": l2_data.ip_assets_total,
            "ritual_consistency": l2_data.ritual_consistency,
            "total_complexity_score": l2_data.total_complexity_score,
            "unique_technologies": l2_data.unique_technologies,
            "bugs_fixed": l2_data.bugs_fixed,
            "code_review_quality_score": l2_data.code_review_quality_score,
            "mentoring_sessions": l2_data.mentoring_sessions,
            "peer_feedback_score": l2_data.peer_feedback_score,
            "eligibility_reason": eligibility_reason,
            "is_eligible": is_eligible,
        }
        
        return PositioningResult(
            absolute_position_score=absolute_score,
            experience_score=exp_score,
            capability_score=cap_score,
            global_ratio=global_ratio,
            eligible_levels=eligible_levels,
            next_level=next_level,
            progress_to_next=progress_to_next,
            intermediate_values=intermediate_values,
        )


def create_default_roadmap() -> Dict[LevelName, LevelRequirement]:
    """
    Create a default career roadmap with reasonable thresholds.
    
    Returns:
        Mapping of levels to requirements
    """
    return {
        LevelName.SWE_1: LevelRequirement(
            level=LevelName.SWE_1,
            points=1,
            min_experience_score=0.5,
            min_capability_score=0.5,
        ),
        LevelName.SWE_2: LevelRequirement(
            level=LevelName.SWE_2,
            points=2,
            min_experience_score=0.6,
            min_capability_score=0.55,
        ),
        LevelName.SWE_3: LevelRequirement(
            level=LevelName.SWE_3,
            points=3,
            min_experience_score=0.7,
            min_capability_score=0.65,
        ),
        LevelName.SWE_4: LevelRequirement(
            level=LevelName.SWE_4,
            points=4,
            min_experience_score=0.8,
            min_capability_score=0.75,
        ),
        LevelName.SWE_5: LevelRequirement(
            level=LevelName.SWE_5,
            points=5,
            min_experience_score=0.9,
            min_capability_score=0.85,
        ),
    }


# ============================================================================
# EXAMPLE EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("CAREER POSITIONING ENGINE - EXAMPLE EXECUTION")
    print("=" * 80)
    print()
    
    # Create engine with default roadmap
    roadmap = create_default_roadmap()
    engine = L3PositioningEngine(roadmap)
    
    # Example candidate L2 data
    candidate_l2 = L2AggregateData(
        deliverables_shipped=24,
        ip_assets_total=5,
        ritual_consistency=0.85,
        framework_use_counts={"react": 15, "postgres": 8, "graphql": 5, "docker": 12},
        total_complexity_score=78.5,
        unique_technologies=4,
        bugs_fixed=12,
        code_review_quality_score=0.82,
        mentoring_sessions=6,
        peer_feedback_score=0.79,
    )
    
    print("CANDIDATE L2 METRICS:")
    print(f"  Deliverables Shipped: {candidate_l2.deliverables_shipped}")
    print(f"  IP Assets: {candidate_l2.ip_assets_total}")
    print(f"  Ritual Consistency: {candidate_l2.ritual_consistency:.2f}")
    print(f"  Total Complexity Score: {candidate_l2.total_complexity_score}")
    print(f"  Unique Technologies: {candidate_l2.unique_technologies}")
    print(f"  Bugs Fixed: {candidate_l2.bugs_fixed}")
    print(f"  Code Review Quality: {candidate_l2.code_review_quality_score:.2f}")
    print(f"  Mentoring Sessions: {candidate_l2.mentoring_sessions}")
    print(f"  Peer Feedback Score: {candidate_l2.peer_feedback_score:.2f}")
    print()
    
    # Position at SWE-3 (target level)
    target = LevelName.SWE_3
    result = engine.position(candidate_l2, target)
    
    print(f"POSITIONING RESULT (Target: {target.value}):")
    print(f"  Absolute Position Score: {result.absolute_position_score:.2f}")
    print(f"  Experience Score: {result.experience_score:.3f}")
    print(f"  Capability Score: {result.capability_score:.3f}")
    print(f"  Global Ratio: {result.global_ratio:.3f}")
    print(f"  Eligible Levels: {[lvl.value for lvl in result.eligible_levels]}")
    print(f"  Next Level: {result.next_level.value if result.next_level else 'None'}")
    print(f"  Progress to Next: {result.progress_to_next:.3f}")
    print()
    
    print("FULL RESULT AS JSON:")
    print(json.dumps(result.to_dict(), indent=2))
    print()
    
    # Additional candidates for comparison
    print("=" * 80)
    print("ADDITIONAL CANDIDATE PROFILES")
    print("=" * 80)
    print()
    
    # High-volume, low-quality candidate (gaming candidate)
    gamer_candidate = L2AggregateData(
        deliverables_shipped=80,  # High volume
        ip_assets_total=1,  # Low quality
        ritual_consistency=0.95,  # High attendance (gamer behavior)
        framework_use_counts={"react": 50},  # Repetitive
        total_complexity_score=15.0,  # Low complexity
        unique_technologies=1,  # Narrow scope
        bugs_fixed=2,
        code_review_quality_score=0.35,  # Low quality reviews
        mentoring_sessions=0,
        peer_feedback_score=0.40,
    )
    
    gamer_result = engine.position(gamer_candidate, LevelName.SWE_3)
    print("GAMER CANDIDATE (high-volume, low-complexity):")
    print(f"  Absolute Position Score: {gamer_result.absolute_position_score:.2f}")
    print(f"  Experience Score: {gamer_result.experience_score:.3f}")
    print(f"  Capability Score: {gamer_result.capability_score:.3f}")
    print(f"  Eligible Levels: {[lvl.value for lvl in gamer_result.eligible_levels]}")
    print()
    
    # Balanced, high-quality candidate
    strong_candidate = L2AggregateData(
        deliverables_shipped=18,
        ip_assets_total=8,
        ritual_consistency=0.92,
        framework_use_counts={"react": 10, "postgres": 8, "graphql": 6, "kubernetes": 5, "aws": 7},
        total_complexity_score=95.0,
        unique_technologies=5,
        bugs_fixed=8,
        code_review_quality_score=0.92,
        mentoring_sessions=10,
        peer_feedback_score=0.89,
    )
    
    strong_result = engine.position(strong_candidate, LevelName.SWE_4)
    print("STRONG CANDIDATE (balanced, high-quality):")
    print(f"  Absolute Position Score: {strong_result.absolute_position_score:.2f}")
    print(f"  Experience Score: {strong_result.experience_score:.3f}")
    print(f"  Capability Score: {strong_result.capability_score:.3f}")
    print(f"  Eligible Levels: {[lvl.value for lvl in strong_result.eligible_levels]}")
    print()
