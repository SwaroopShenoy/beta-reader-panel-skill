# Examples

`sample-output/` shows what the skill writes next to a manuscript, produced by running the real scripts on the
fictional novel *The Lantern Keeper* (the example project shipped with manuscript-editor) using the canned
model replies in this folder.

| File | What it is |
|---|---|
| `sample-analysis-ch1.txt` | A model reply in analyst format (`OPENER:`, `STORY_TYPE:`, ...). |
| `sample-reaction-ch1.txt` | A model reply in persona format (`REACTION:`, `LIKED:`, ...). |
| `sample-output/_story_analysis/living_reference.md` | Analyst record after chapter 1. |
| `sample-output/_beta_reviews/panel.md` | The locked-in panel (Elsa and Wilson). |
| `sample-output/_beta_reviews/<persona>/living_reference.md` | One reader's private record. |

To reproduce on a copy of the project:

```
python toolkit/init_analyst.py <project-copy>
python toolkit/build_analyst_prompt.py <project-copy> <project-copy> "Chapter 1" --out bundle.txt
# give bundle.txt to a model, save its reply as reply.txt, then:
python toolkit/record_analysis.py <project-copy> "1 - Chapter 1" reply.txt
```

The replies here are hand-written stand-ins; real runs produce them with Claude.
