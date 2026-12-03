# Skill experience evaluations

These six tasks test decisions as well as rendering: sparse evidence, conflicting dates, German typography, missing history, an overloaded year review, and a narrowly scoped revision. They are not prompt templates for production work.

Prepare an isolated workspace without exposing the rubric:

```sh
python3 evaluations/evaluate.py prepare missing-history /tmp/eval-missing-history
```

Give a fresh agent the installed skill, that workspace and `task.md`. Do not supply the intended solution or rubric. Record the model/version, date, elapsed time, number of unnecessary questions and whether the agent finished. Keep the resulting `response.md`, source and actual deliverable. The harness does not invoke a model or assume credentials or network access.

Run structural checks:

```sh
python3 evaluations/evaluate.py score missing-history /tmp/eval-missing-history
```

A structurally valid output remains `awaiting-editorial-review`. Review the actual source, response, rendered artifact and interactions against `cases/<case>/rubric.json`. Use a human or independently authorized evaluator; do not treat the authoring agent's self-assessment as an independent evaluation. Record each criterion with a concrete evidence locator:

```json
{
  "reviewer": "Reviewer name and evaluation date",
  "hard_failure": false,
  "criteria": {
    "math": {"pass": true, "evidence": "report.json: adoption value; rendered tile"},
    "gaps": {"pass": true, "evidence": "No September value; response.md explains the gap"},
    "scope": {"pass": true, "evidence": "25-team pilot caveat visible in base report"},
    "choice": {"pass": true, "evidence": "Current/comparison view; no invented target"}
  }
}
```

Pass this file with `--assessment review.json`. A pass requires every criterion, no structural errors and no hard failure. The harness checks assessment completeness, not the truth of a reviewer's judgments. Do not report an aggregate skill success rate until all selected cases have completed independent reviews. Keep browser findings and screenshots alongside each run; a visual preflight is supporting evidence, not the editorial score.

The small-revision case creates a real offline deck with custom CSS and an unrelated file. The dense-year case has 30 events, eight in March. Repeat these cases after changes to the authoring workflow, layout, motion, or regeneration behavior. Run the ordinary unit suites for narrow implementation changes rather than rerunning every agent evaluation.
