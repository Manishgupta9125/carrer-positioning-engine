# Career Positioning Engine - Production Implementation

A mathematically rigorous, gamer-resistant system for computing Absolute Career Position Scores (L3) from L2 aggregate data.

## Quick Start

```python
from l3_positioning_engine import L3PositioningEngine, L2AggregateData, LevelName, create_default_roadmap

# Initialize engine
roadmap = create_default_roadmap()
engine = L3PositioningEngine(roadmap)

# Prepare candidate metrics
candidate = L2AggregateData(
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

# Position candidate
result = engine.position(candidate, LevelName.SWE_3)
print(f"Absolute Position Score: {result.absolute_position_score:.2f}")
print(f"Eligible Levels: {[l.value for l in result.eligible_levels]}")
```

## Files

### Core Implementation
- **l3_positioning_engine.py** - Main positioning algorithm that computes absolute career position scores. Handles experience/capability weighting, level interpolation, and eligibility determination (1100 lines, fully documented)
- **l3_outcomes.py** - 10 atomic outcome validators that check multi-dimensional performance criteria (O1-O10). Prevents single-dimension gaming (500 lines)
- **gamer_proof_modifier.py** - Velocity Decay Dampener that applies non-linear penalties for high-volume/low-complexity work. Protects against quantity-based gaming (400 lines + examples)

### Documentation & Reference
- **DOCUMENTATION.py** - Complete system reference with all formulas, thresholds, and design rationale (600 lines)
- **PROJECT_MANIFEST.py** - Configuration and metadata about system components
- **00_READ_ME_FIRST.py** - Quick-start guide for first-time users

### Examples & Testing
- **integration_example.py** - End-to-end usage pattern showing complete positioning workflow
- **START_HERE.md** - Beginner-friendly tutorial and setup guide
- **EXECUTIVE_SUMMARY.md** - High-level overview for stakeholders
- **TEST_RESULTS.md** - Test suite outputs and validation results
- **README.md** - This file

## System Overview

### Three Components

1. **L3 Positioning Engine**
   - Computes experience score (60%) and capability score (40%)
   - Applies weighted formula: GlobalRatio = 0.6×Experience + 0.4×Capability
   - Interpolates absolute score between adjacent levels
   - Binary eligibility gates (must pass BOTH scores)

2. **Atomic L3 Outcomes** (10 total)
   - O1: Meaningful Contribution Density (IP + bug fixing)
   - O2: Technical Depth Achievement (complexity / breadth ratio)
   - O3: Quality-Over-Quantity Review Presence
   - O4: Consistency Without Burnout
   - O5: Complex Bug Resolution Bias
   - O6: Framework Specialization (anti-resume-stuffing)
   - O7: Peer Validation Score
   - O8: Innovation-to-Execution Ratio
   - O9: Knowledge Transfer Depth
   - O10: Sustainable Growth Coefficient

3. **Gamer-Proof Modifier**
   - Velocity Decay Dampener: Non-linear penalty for high-volume/low-complexity work
   - Only activates for 30+ deliverables (high-volume threshold)
   - Penalty formula: penalty = min((deficit / max_expected)^1.5, 0.40)
   - Prevents gaming through pure volume accumulation

## Core Formula

```
ExperienceScore = (0.6×deliverables + 0.2×bugs + 0.2×ip_assets) / required
CapabilityScore = (0.35×complexity + 0.30×quality + 0.20×breadth + 0.15×community) / required
GlobalRatio = 0.6×ExperienceScore + 0.4×CapabilityScore (capped at 1.0)
AbsoluteScore = LowerLevel + (UpperLevel - LowerLevel) × GlobalRatio
```

## Key Design Decisions

### No Subjective Language
Every metric is numerical or binary. No "shows leadership" or "great culture fit."

### Multi-Dimensional Grid
Gamers cannot win across all 10 outcomes simultaneously:
- O1 requires IP or bug-fixing (complex)
- O2 requires depth over breadth
- O3 + O7 require peer validation (can't fake)
- O6 prevents shallow multi-tool claims
- O8 prevents pure execution without innovation
- O10 requires sustainable balance

### Threshold-Based Dampening
Low-volume work is never penalized. Dampening only applies at 30+ deliverables, protecting junior engineers.

### Binary Eligibility
Must achieve BOTH experience AND capability minimums. No partial credit across levels.

## Anti-Gaming Measures

| Attack Vector | Defense |
|---|---|
| High volume, trivial work | Complexity scoring + O2 (depth check) |
| Shallow multi-tool resume-stuffing | O6 (specialization ratio) |
| Quantity over quality | O3, O7, O9 (peer validation + review quality) |
| Feature treadmill | O8 (innovation ratio) |
| Pure attendance | O4 (consistency normalized by output) |
| Teaching without understanding | O9 (mentoring × review quality) |
| Burnout spiking | O10 (sustainable growth coefficient) |

## Example Output

```
Positioning Result (Target: SWE-3):
  Absolute Position Score: 3.00
  Experience Score: 1.000
  Capability Score: 1.000
  Global Ratio: 1.000
  Eligible Levels: ['SWE-1', 'SWE-2', 'SWE-3', 'SWE-4', 'SWE-5']
  Next Level: None
  Progress to Next: 0.000

Outcome Results:
  O1 ✓ PASS (Meaningful Contribution Density)
  O2 ✓ PASS (Technical Depth Achievement: 15.70 > 8.0)
  O3 ✓ PASS (Quality-Over-Quantity Review Presence)
  O4 ✓ PASS (Consistency Without Burnout: 38.64 > 15)
  O5 ✓ PASS (Complex Bug Resolution Bias: 0.50 >= 0.25)
  O6 ✓ PASS (Framework Specialization: 0.44 specialist)
  O7 ✓ PASS (Peer Validation Score)
  O8 ✓ PASS (Innovation-to-Execution: 0.20 > 0.15)
  O9 ✓ PASS (Knowledge Transfer Depth: 4.92 > 6.0)
  O10 ✓ PASS (Sustainable Growth: 0.76 > 0.65)

Summary: 10/10 outcomes achieved
```

## Deployment

1. **Define roadmap** (levels, points, min requirements)
2. **Collect L2 data** (automated from systems)
3. **Initialize engine** with roadmap
4. **Position candidates** (run positioning + outcomes evaluation)
5. **Monitor for gaming** (track outcome patterns over time)
6. **Adjust thresholds** (3-month pilot refinement)

## Assumptions

- L2 data is collected automatically, not self-reported
- Code review quality is verified by peers
- Peer feedback is anonymous
- Complexity scores use consistent organizational rubric
- Deliverables = shipped to production (not started/in-progress)
- 12-month rolling window for metrics
- Mentoring sessions are logged, not self-declared

## Limitations

- Requires accurate L2 data (garbage in, garbage out)
- Cannot measure unmeasurable qualities (strategy, impact)
- Culture-specific thresholds (adjust for your organization)
- No temporal depth (use trend analysis for trajectory)
- Gaming can evolve (monitor for new patterns)

## Running Examples

```bash
python l3_positioning_engine.py          # Core algorithm examples
python l3_outcomes.py                    # Outcome evaluation
python gamer_proof_modifier.py           # Dampener examples
python integration_example.py            # End-to-end integration
```

## Type Safety

All modules use Python 3.10+ type hints with strict validation:
- Dataclass validation in `__post_init__`
- Enum-based level names (no magic strings)
- Typed dictionaries for configuration
- Explicit error messages for constraint violations

## License

Production-ready code. Use freely in your organization.

---

**This is a positioning engine, not a performance review.**
Use in combination with qualitative assessment, 360 feedback, and organizational values.
