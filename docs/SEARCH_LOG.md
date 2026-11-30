# Existing-solutions search log

Search date: 2026-11-30. This log records the actual scoped searches used for
`docs/EVALUATION.md`; it is not a systematic review and does not prove absence.

## Queries and coverage

| Source | Query or action | Purpose |
|---|---|---|
| Web/GitHub | `site:github.com Hall effect carrier density analysis Python tight binding` | Find combined Hall and tight-binding software |
| Web/GitHub | `site:github.com "Hall coefficient" "carrier concentration" python` | Find conventional Hall extraction and analysis tools |
| GitHub search | `Hall effect carrier density` | Find directly adjacent Hall repositories |
| Web/GitHub | `site:github.com "SKILL.md" scientific data validation research agent` | Find scientific Agent Skill collections |
| Web/GitHub | `site:github.com "Q1D" "Hall" "PBTTT"` | Find a direct Q1D polymer Hall implementation |
| K-Dense repository tree | Filter paths for `hall`, `transport`, `uncertainty`, `materials` | Check the general scientific collection for a Hall-specific skill |

No direct public Q1D Hall-inversion SKILL was found in these searches. This is a
bounded search result, not evidence that no such private or unindexed project
exists. User complaints were not systematically analysed; repository issue
samples are outside this search.

## Included adjacent projects

| Project | Observed role | Maintenance/popularity snapshot | Reason for inclusion |
|---|---|---|---|
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | General scientific Agent Skills | 59,006 GitHub stars; pushed 2026-11-30 | High-visibility general skill collection |
| [joselado/pyqula](https://github.com/joselado/pyqula) | General tight-binding and quantum transport | 147 stars; pushed 2026-11-30 | Strong general lattice-model capability |
| [anushkaphy2003/Hall-effect-transport-analysis](https://github.com/anushkaphy2003/Hall-effect-transport-analysis) | Germanium Hall fitting and residuals | 0 stars; pushed 2026-05-15 | Direct upstream Hall-analysis example |
| [AryamAloqayli/hall_effect_monte_carlo](https://github.com/AryamAloqayli/hall_effect_monte_carlo) | Hall measurement Monte Carlo uncertainty | 0 stars; pushed 2026-03-30 | Direct Hall-uncertainty example |

Star and push values are snapshots, not quality scores. The two small Hall
repositories are included for task adjacency, not described as leading projects.
No code was copied from any listed repository.

## Remaining search gaps

- No exhaustive paper review of every Hall-correction mechanism.
- No community-forum or issue-level thematic analysis of user complaints.
- No direct same-task public skill available for a head-to-head benchmark.
- No archived external repository revisions beyond the links and dated snapshot.
