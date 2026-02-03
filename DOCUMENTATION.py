"""
CAREER POSITIONING ENGINE - COMPLETE DOCUMENTATION

A production-quality system for computing Absolute Career Position Scores (L3)
from structured L2 aggregate data using strict eligibility logic and gamer-proof
mathematical formulas.

==============================================================================
EXECUTIVE SUMMARY
==============================================================================

This system serves ONE PURPOSE: mathematically position a person on a career
roadmap using provable, numerical metrics.

It is NOT:
- A performance review system
- A salary determinant
- A subjective assessment
- A measure of "goodness" or "worth"

It IS:
- A mechanical positioning engine
- Binary-safe (no gray areas)
- Gamer-resistant (high-volume/low-quality gaming is penalized)
- Explainable (every number traces back to L2 counts)


==============================================================================
SYSTEM ARCHITECTURE
==============================================================================

1. L3 POSITIONING ENGINE (l3_positioning_engine.py)
   - Core algorithm for computing absolute position scores
   - Implements weighted experience + capability model
   - Enforces mechanical eligibility gates
   - Outputs: Score, intermediate values, eligible levels

2. ATOMIC L3 OUTCOMES (l3_outcomes.py)
   - 10 binary/numeric outcome definitions
   - Each provable from L2 metrics
   - Each includes anti-gaming logic
   - Used for career progression validation

3. GAMER-PROOF MODIFIER (gamer_proof_modifier.py)
   - Velocity Decay Dampener for experience scores
   - Prevents high-volume/low-complexity gaming
   - Non-linear penalty based on complexity deficit
   - Threshold-based activation (high-volume only)


==============================================================================
CORE FORMULAS
==============================================================================

EXPERIENCE SCORE (Contribution):
────────────────────────────────
actual_experience = (deliverables_shipped × 0.6) 
                  + (bugs_fixed × 0.2) 
                  + (ip_assets_total × 0.2)

experience_score = actual_experience / required_experience
experience_score = min(experience_score, 1.0)  # CAP at 1.0

RATIONALE:
- 60% weight on shipping (primary)
- 20% weight on bug-fixing (reliability)
- 20% weight on IP creation (innovation)
- Capping prevents false confidence in scores > 1.0


CAPABILITY SCORE (How person thinks):
──────────────────────────────────────
actual_capability = (total_complexity_score × 0.35)
                  + ((code_review_quality + peer_feedback) / 2 × 0.30)
                  + (unique_technologies × 0.20)
                  + ((mentoring_sessions + ritual_consistency) / 2 × 0.15)

capability_score = actual_capability / required_capability
capability_score = min(capability_score, 1.0)  # CAP at 1.0

RATIONALE:
- 35% weight on complexity (technical depth)
- 30% weight on quality (code review + peer feedback)
- 20% weight on breadth (unique technologies)
- 15% weight on community (mentoring + consistency)


GLOBAL RATIO (Weighted combination):
────────────────────────────────────
global_ratio = (experience_score × 0.6) + (capability_score × 0.4)
global_ratio = min(global_ratio, 1.0)  # CAP at 1.0

RATIONALE:
- 60% weight on contribution (what was delivered)
- 40% weight on capability (how the person thinks)
- This balance prevents "brilliant but unproductive" profiles


ABSOLUTE POSITION SCORE:
───────────────────────
For level L at index idx:
lower_level_points = roadmap[idx-1].points
upper_level_points = roadmap[idx].points

absolute_score = lower_level_points 
               + (upper_level_points - lower_level_points) × global_ratio

EXAMPLE:
- SWE-1 = 1 point
- SWE-2 = 2 points
- If global_ratio = 0.65 for SWE-2:
  score = 1 + (2 - 1) × 0.65 = 1.65


MECHANICAL ELIGIBILITY GATE:
────────────────────────────
To be eligible for level L, candidate must satisfy:
- experience_score >= level_requirement.min_experience_score
- capability_score >= level_requirement.min_capability_score

If either is false, the candidate cannot progress to that level,
regardless of absolute score.

Example threshold: SWE-3 requires 0.70 experience AND 0.65 capability.


VELOCITY DECAY DAMPENER (Anti-Gaming):
───────────────────────────────────────
IF deliverables_shipped >= volume_threshold (30):
    complexity_ratio = total_complexity_score / deliverables_shipped
    deficit = max_complexity_per_delivery - complexity_ratio
    
    IF deficit > 0:
        deficit_ratio = deficit / max_complexity_per_delivery
        raw_penalty = deficit_ratio ^ decay_exponent  # exponent = 1.5
        penalty = min(raw_penalty, max_penalty_ratio)  # max = 0.40
    ELSE:
        penalty = 0

    dampened_experience_score = experience_score × (1 - penalty)
    dampened_experience_score = min(dampened_experience_score, 1.0)

EFFECT:
- High complexity (avg 3.2+) + high volume → no penalty
- Low complexity (avg 0.8) + high volume → 40% penalty
- Low volume (< 30) → no dampening applied


==============================================================================
L2 INPUT METRICS (Required)
==============================================================================

deliverables_shipped: int
  Number of features/fixes shipped to production.
  Counter-measure: Can be inflated; mitigated by complexity & outcome checks.

ip_assets_total: int
  Count of created/owned IP assets (frameworks, tools, patents, algorithms).
  Counter-measure: Hard to fake; requires origination.

ritual_consistency: float [0, 1.0]
  Fraction of expected team rituals attended (standups, planning, retros).
  Counter-measure: Attendance alone doesn't raise scores (paired with delivery).

framework_use_counts: Dict[str, int]
  Breakdown of framework usage by tool name.
  Counter-measure: Specialization ratio (O6) prevents shallow multi-tool claims.

total_complexity_score: float
  Sum of complexity scores for all deliverables.
  Counter-measure: Central to all dampening logic.

unique_technologies: int
  Count of distinct technologies used.
  Counter-measure: Divided by complexity in O2 to prevent breadth gaming.

bugs_fixed: int
  Count of bugs resolved.
  Counter-measure: Difficult to fake; requires problem-solving.

code_review_quality_score: float [0, 1.0]
  Average quality rating of code reviews given by this person.
  Counter-measure: Peer-reviewed (can't self-rate).

mentoring_sessions: int
  Count of 1:1 mentoring or teaching sessions conducted.
  Counter-measure: Paired with review quality in O9 (exposure risk).

peer_feedback_score: float [0, 1.0]
  Average feedback score from peers.
  Counter-measure: Requires alignment with review quality (O7).


==============================================================================
ROADMAP DEFINITION
==============================================================================

A roadmap maps levels to requirements:

{
  "SWE-1": {
    "level": "SWE-1",
    "points": 1,
    "min_experience_score": 0.5,
    "min_capability_score": 0.5
  },
  "SWE-2": {
    "level": "SWE-2",
    "points": 2,
    "min_experience_score": 0.6,
    "min_capability_score": 0.55
  },
  ...
}

RULES:
1. Points must strictly increase (1 < 2 < 3 < 4 < 5).
2. Min scores should increase (tighter gates for higher levels).
3. All levels must be defined.


==============================================================================
10 ATOMIC L3 OUTCOMES
==============================================================================

O1: Meaningful Contribution Density
    Type: BINARY
    Trigger: (deliverables > 0 AND ip_assets >= 2) OR (bugs_fixed >= deliverables * 0.33)
    Gamer Counter: Forces IP creation or substantial bug-fixing (complex, unscalable).

O2: Technical Depth Achievement
    Type: NUMERIC (threshold: 8.0)
    Trigger: complexity_score / (unique_technologies + 1)
    Gamer Counter: Penalizes breadth-chasing without depth.

O3: Quality-Over-Quantity Review Presence
    Type: BINARY
    Trigger: review_quality >= 0.75 AND mentoring >= 4
    Gamer Counter: Requires both measurable quality AND substantive teaching.

O4: Consistency Without Burnout
    Type: NUMERIC (threshold: 15)
    Trigger: (ritual_consistency * 100) / (deliverables / 20 + 1)
    Gamer Counter: Prevents burnout-faking or slacking.

O5: Complex Bug Resolution Bias
    Type: BINARY
    Trigger: bugs_fixed > 0 AND (bugs_fixed / deliverables >= 0.25)
    Gamer Counter: Requires engagement with reliability, not just features.

O6: Framework Specialization
    Type: NUMERIC (threshold: 0.5)
    Trigger: max_framework_count / sum_framework_counts
    Gamer Counter: Exposes resume-stuffing (1 hour in 10 frameworks).

O7: Peer Validation Score
    Type: BINARY
    Trigger: peer_feedback >= 0.75 AND review_quality >= 0.70
    Gamer Counter: Requires alignment (peers can't rate charmer with weak reviews).

O8: Innovation-to-Execution Ratio
    Type: NUMERIC (threshold: 0.15)
    Trigger: (ip_assets + 1) / (deliverables + 1)
    Gamer Counter: Prevents pure feature treadmill.

O9: Knowledge Transfer Depth
    Type: NUMERIC (threshold: 6.0)
    Trigger: mentoring_sessions * review_quality
    Gamer Counter: Teaching requires demonstrable understanding.

O10: Sustainable Growth Coefficient
    Type: NUMERIC (threshold: 0.65)
    Trigger: Weighted composite of consistency, learning, problem-solving, peer respect
    Gamer Counter: All 4 pillars must align; faking one exposes weakness in others.


==============================================================================
GAMER-RESISTANT DESIGN PRINCIPLES
==============================================================================

1. MULTI-DIMENSIONAL GRID
   Single metrics are gameable. This system requires:
   - High deliverables (volume)
   - High complexity (depth)
   - High quality (reviews, peers)
   - High consistency (rituals)
   - High innovation (IP)
   Satisfying all 5 requires genuine work.

2. BINARY ELIGIBILITY GATES
   Must pass SWE-1 ENTIRELY before earning progress on SWE-2.
   No partial credit = no gradual gaming.

3. THRESHOLD ACTIVATION
   Velocity dampening only applies to high-volume work (30+).
   Prevents penalizing early-career, lower-volume contributions.

4. COMPLEXITY AS NUMERAIRE
   All gaming attempts eventually expose low complexity.
   Hard to inflate complexity without doing hard work.

5. SOCIAL PROOF PAIRING
   Peer feedback + measured quality must align (O7).
   Prevents popularity gaming.

6. INVERSE DIFFICULTY
   Bug-fixing, teaching, IP creation are complex to game.
   Volume is easy; quality is hard. System enforces quality.

7. NON-LINEAR PENALTIES
   Penalty curve is exponential (^1.5).
   Incremental gaming doesn't work; must either go all-in or quit.


==============================================================================
EXAMPLE: HIGH-VOLUME GAMER vs. BALANCED PROFESSIONAL
==============================================================================

GAMER PROFILE:
- Deliverables: 80
- IP Assets: 1
- Bugs Fixed: 2
- Review Quality: 0.35
- Complexity Score: 15.0 (avg 0.19 per delivery)
- Mentoring: 0
- Peer Feedback: 0.40

BASE MODEL SCORES:
- Experience Score: 0.92
- Capability Score: 0.20
- Global Ratio: 0.68
- Absolute Position Score: 3.68

WITH GAMER-PROOF DAMPENER:
- Complexity Ratio: 0.19 (vs. expected 2.0)
- Deficit Ratio: 0.905 (90.5% below expected)
- Penalty: 40% (capped)
- Dampened Experience Score: 0.552
- Adjusted Global Ratio: 0.447
- Adjusted Absolute Position Score: 2.45

OUTCOME RESULTS:
- O1 (Meaningful Contribution): FAIL (no IP, few bugs)
- O2 (Technical Depth): FAIL (0.15 vs. threshold 8.0)
- O3 (Quality Review): FAIL (0.35 < 0.75)
- O4 (Consistency): PASS (high attendance)
- O5 (Bug Resolution): FAIL (2 bugs vs. 20 required)
- O6 (Specialization): PASS (monolithic React)
- O7 (Peer Validation): FAIL (poor feedback + reviews)
- O8 (Innovation): FAIL (0.026 vs. threshold 0.15)
- O9 (Knowledge Transfer): FAIL (0 mentoring)
- O10 (Sustainable Growth): FAIL (0.325 vs. 0.65)

RESULT: 2/10 outcomes. Gaming pattern detected.


BALANCED PROFESSIONAL:
- Deliverables: 24
- IP Assets: 5
- Bugs Fixed: 12
- Review Quality: 0.82
- Complexity Score: 78.5 (avg 3.27 per delivery)
- Mentoring: 6
- Peer Feedback: 0.79

BASE MODEL SCORES:
- Experience Score: 1.0
- Capability Score: 1.0
- Global Ratio: 1.0
- Absolute Position Score: 3.0

WITH GAMER-PROOF DAMPENER:
- Complexity Ratio: 3.27 (above expected 2.0)
- Deficit: 0 (no penalty)
- Dampened Experience Score: 1.0 (unchanged)
- Final Absolute Position Score: 3.0 (unchanged)

OUTCOME RESULTS:
- O1-O10: 10/10 PASS

RESULT: 10/10 outcomes. High-quality profile.


==============================================================================
DEPLOYMENT CHECKLIST
==============================================================================

[ ] Roadmap definition (levels, points, thresholds)
[ ] L2 data collection pipeline (automatic extraction from systems)
[ ] L3 engine initialization with roadmap
[ ] Gamer-proof modifier configuration (volume threshold, decay exponent)
[ ] Outcome evaluation for all candidates
[ ] Manual spot-checks (verify scores align with expectations)
[ ] Documentation: what each metric means to employees
[ ] Retro-fitting existing employee data
[ ] Monitoring: track gaming attempts over time
[ ] Adjustment: refine thresholds based on 3-month pilot
[ ] Communication: explain why this is NOT a performance review


==============================================================================
KNOWN LIMITATIONS
==============================================================================

1. Requires accurate L2 data
   - If metrics are garbage, scores are garbage
   - Garbage in, garbage out principle applies

2. Cannot measure unmeasurable qualities
   - Long-term strategy, organizational impact, etc.
   - This is a positioning engine, not a holistic evaluation

3. Gaming can evolve
   - If gamers learn the formula, they'll adapt
   - Regularly audit outcomes for new patterns

4. Culture-specific thresholds
   - Different organizations need different weights
   - Startup vs. enterprise may require different roadmaps

5. No temporal depth
   - This snapshot doesn't measure trajectory
   - Use trend analysis to catch deteriorating performers


==============================================================================
ASSUMPTIONS STATED
==============================================================================

1. L2 data is collected automatically (not self-reported).
2. Code review quality is verified by peer review (not self-rated).
3. Peer feedback is anonymous (prevents personal bias).
4. Complexity scores are normalized across the org (consistent rubric).
5. "Deliverables" = shipped to production (not started or in-progress).
6. Roadmap levels are 5 (SWE-1 to SWE-5); easily extensible.
7. A 12-month rolling window for L2 metrics (not lifetime).
8. Mentoring sessions are logged (not self-declared).
9. IP assets are verified by leadership (not self-claimed).
10. Ritual consistency is measured from calendar attendance + activity logs.


==============================================================================
RUNNING THE SYSTEM
==============================================================================

BASIC USAGE:

  from l3_positioning_engine import L3PositioningEngine, L2AggregateData, create_default_roadmap

  roadmap = create_default_roadmap()
  engine = L3PositioningEngine(roadmap)

  l2_data = L2AggregateData(
    deliverables_shipped=24,
    ip_assets_total=5,
    ritual_consistency=0.85,
    framework_use_counts={"react": 15, "postgres": 8},
    total_complexity_score=78.5,
    unique_technologies=2,
    bugs_fixed=12,
    code_review_quality_score=0.82,
    mentoring_sessions=6,
    peer_feedback_score=0.79,
  )

  result = engine.position(l2_data, LevelName.SWE_3)
  print(result.to_dict())


WITH GAMER-PROOF DAMPENER:

  from gamer_proof_modifier import VelocityDecayDampener

  dampener = VelocityDecayDampener()
  dampened_score, intermediate = dampener.apply_dampening(
    base_experience_score=0.90,
    total_complexity_score=15.0,
    deliverables_shipped=80
  )
  print(f"Dampened: {dampened_score:.3f}")


EVALUATE OUTCOMES:

  from l3_outcomes import evaluate_all_outcomes

  results = evaluate_all_outcomes(l2_data_dict)
  passed = sum(1 for r in results.values() if r.get('passed'))
  print(f"Passed {passed}/10 outcomes")


==============================================================================
FINAL NOTES
==============================================================================

This engine is:
✓ Mathematically rigorous
✓ Explainable (every number traces back)
✓ Gamer-resistant (10 anti-gaming outcomes + dampener)
✓ Mechanical (no subjective judgment)
✓ Production-ready (type-hints, validation, error handling)

This engine is NOT:
✗ A performance review (use 360 feedback for that)
✗ A salary determinant (policy decision above this system)
✗ A measure of worth (positioning is not judgment)
✗ A complete picture (use alongside qualitative assessment)

The system's job: POSITION a person on a roadmap using proven metrics.
Nothing more. Nothing less.
"""

print(__doc__)
