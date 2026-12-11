# beta-reader-panel

A [Claude Code](https://claude.com/claude-code) skill that reads your novel chapter by chapter and gives you
reader-side feedback, in one of two modes:

- **Analyst mode (default).** One continuously updated read of your book: what kind of story it is so far,
  a detailed chapter summary, an honest look at the writing with a rating, and who is involved and how their
  relationships stand. It has a real voice: witty, engaged, and deliberately not a cheerleader.
- **Panel mode.** Two or three beta readers, picked at random from a roster of 11 (teens, young adults,
  adults, middle-aged, older, genre super-fan, casual, craft critic). Each one reacts in character, with
  private memory, so no reader is influenced by another's opinion.

Both modes are about how the story *reads*. They never edit your text. For line edits and copyedits, use the
companion skill, **manuscript-editor**.

## What you get

For every chapter, analyst mode adds an entry to `_story_analysis/living_reference.md` next to your
manuscript: opener, story type, summary, writing quality, rating, characters and relationships, and an
optional sidebar. A "Running notes" block at the top is rebuilt each time, so the cast roster and rating
history stay cumulative without re-sending every earlier chapter in full.

Panel mode keeps one private file per reader under `_beta_reviews/<persona>/living_reference.md`, with their
reaction, likes and dislikes, predictions, rating, favourite and least-favourite characters, running theories
and open questions.

See [examples/](examples/) for sample output on a short fictional novel.

## Requirements

- [Claude Code](https://claude.com/claude-code)
- Python 3.9 or newer (standard library only)
- The **manuscript-editor** skill installed alongside this one. Its `nw_tool.py` is how chapters are read.
  This skill only ever reads your manuscript and never writes to it.

Your manuscript can be a [novelWriter](https://novelwriter.io) project folder or a single flat Markdown file.

## Install

Install manuscript-editor first, then this skill, into your Claude Code skills folder:

```
git clone https://github.com/SwaroopShenoy/beta-reader-panel-skill.git ~/.claude/skills/beta-reader-panel
```

On Windows PowerShell, use `$env:USERPROFILE\.claude\skills\beta-reader-panel` as the target. Claude Code
discovers skills in that folder automatically.

The prompt builders look for `nw_tool.py` in the sibling `manuscript-editor` folder first, then in
`~/.claude/skills/manuscript-editor`. If you keep it elsewhere, set the `NW_TOOL_PATH` environment variable to
the file.

## Usage

Just ask in Claude Code:

> "Review chapter 3 of my novel in `~/Writing/the-lantern-keeper`."

That runs analyst mode. The first reply asks only which manuscript you mean (skipped if it is obvious), and
the chapter's analysis follows in the same turn. Every later chapter extends the same record, so callbacks to
earlier chapters work.

> "What would beta readers think of chapter 3?"

That switches to panel mode. The first run picks and locks in 2-3 readers for the manuscript. After that,
every panel member reacts to each chapter independently, from only what they have "read" so far.

You can also ask for specific readers by name, for example Elsa and Wilson.

## How it works

The mechanical parts are plain Python, so they cost no tokens: assembling context, parsing a reply into
fields, rebuilding the running notes. The only model step is a single text-in, text-out call.

| Script | Mode | Job |
|---|---|---|
| `toolkit/init_analyst.py` | analyst | Create `_story_analysis/living_reference.md` (never overwrites). |
| `toolkit/build_analyst_prompt.py` | analyst | Bundle chapter + history + format instructions. `--history N` sets how many earlier entries are kept in full (default 30, enough for a whole novel). |
| `toolkit/record_analysis.py` | analyst | Parse the reply into the chapter log and rebuild running notes. |
| `toolkit/select_panel.py` | panel | Pick 2-3 personas (`--list` shows the roster, `--personas a,b` chooses). Idempotent. |
| `toolkit/build_persona_prompt.py` | panel | Bundle one persona's card, trimmed history (default 8 entries) and the chapter. |
| `toolkit/record_reaction.py` | panel | Parse a persona's reaction into their file; flags malformed replies with a warning mark. |

Panel mode gets real isolation by running each reader as its own subagent with a self-contained prompt that
never mentions the others. Analyst mode has only one voice, so it runs directly in the main conversation.

## The roster

| Slug | Reader |
|---|---|
| `teen_male`, `teen_female` | Rohan, Priya (16) |
| `ya` | Ananya (21, college) |
| `adult_late20s30s`, `late20s30s_male` | Fatima (34), Arjun (29) |
| `middle_aged`, `middle_aged_female` | Deepak (47), Lakshmi (45) |
| `older` | Meenakshi (68) |
| `super_fan` | Naveen (25, genre super-fan) |
| `casual_reluctant` | Wilson (38, rarely reads) |
| `craft_critic` | Elsa (52, former editor) |

Each card in `toolkit/personas/` is a short Markdown file. Edit them or add your own and extend the roster in
`select_panel.py`.

## Using with other models and agents

The scripts never call a model. They build a text bundle and parse a plain `KEY: value` reply, so any LLM can play
the reader or analyst: paste the bundle into it, save its reply to a file, and run the matching `record_*.py`
script. In panel mode, use a separate session per reader to keep them isolated. The `preferred_model` field on each
persona card (`haiku`, `sonnet`, `opus`) is only a small / mid / strongest capability hint, so map it to whatever
your provider offers. `SKILL.md` is written for Claude Code, but its steps are ordinary shell commands.

## Limitations

- Reactions are simulated readers, not real ones. Treat them as a mirror for pacing, clarity and tone, not as
  market research.
- Panel mode spawns subagents, which carry a fixed token overhead each. Analyst mode does not.
- Very long books may want a smaller `--history` in panel mode; analyst mode defaults to the whole book.

## Tests

```
python -m unittest discover -s tests
```

The tests run the scripts on a small fictional project and need no network and no model.

## Companion skill

[manuscript-editor](https://github.com/SwaroopShenoy/manuscript-editor-skill): safe, chapter-by-chapter line editing for novelWriter
and Markdown manuscripts.

## Author

Created and maintained by [Swaroop Shenoy](https://github.com/SwaroopShenoy). Issues and pull requests are welcome at <https://github.com/SwaroopShenoy/beta-reader-panel-skill>.

## License

MIT. See [LICENSE](LICENSE).

---

*beta-reader-panel by Swaroop Shenoy, MIT licensed.*
