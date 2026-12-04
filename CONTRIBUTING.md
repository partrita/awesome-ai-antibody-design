# Contributing

Thanks for helping keep this list useful. The bar is deliberately practical: **would someone
running an antibody-design pipeline be able to use this today?**

## What belongs here

An entry needs all of the following:

1. **Directly relevant** to computational antibody, nanobody or biologics design — structure
   prediction, generative design, affinity maturation, developability, or the data/benchmarks
   used to evaluate them.
2. **Publicly accessible** — open-source code, or a dataset/benchmark with a documented access
   route (registration is fine; a sales call is not).
3. **A working link** to the primary source. Preprints are acceptable; a blog post alone is not.
4. **A reference** — paper, preprint or project documentation — so readers can judge it.

Not accepted: closed commercial platforms, link farms, courses behind a paywall, or a generic
protein tool with no plausible antibody use.

## Format

One row in the table of the most fitting section:

```markdown
| [Project name](https://github.com/owner/repo) | One sentence: what it gives you. | When to reach for it, caveats, licence. |
```

House style:

- Sentence case, no trailing full stop in the name column.
- Describe *what it does*, not "state-of-the-art" or "revolutionary".
- Say the licence in the notes when it restricts commercial use.
- Keep the table alphabetical within a section where practical.
- One entry per pull request is easiest to review, but a themed batch is fine.

## Pull request checklist

- [ ] The link resolves (open it in a private window).
- [ ] The project is not already listed elsewhere in the file.
- [ ] The description is your own wording, not a copy of the abstract.
- [ ] `python scripts/fetch_papers.py --dry-run` still runs if you touched the script.
- [ ] You did not edit the `<!-- weekly-papers -->` block by hand.

The weekly workflow appends candidates to that block. Move anything worth keeping into the
curated tables and delete the rest when you review its pull request.

## Review

A maintainer reviews within about a week. If a project is promising but immature, it may be
merged with a note such as "early-stage" rather than rejected. If you disagree with a removal,
open an issue with the evidence — the list should be curated, not merely long.

## Adding a resource without editing Markdown

Use the [Add a resource](https://github.com/partrita/awesome-ai-antibody-design/issues/new?template=add-resource.yml)
issue form. Include the link and one sentence; a maintainer will handle the formatting.

## Licence of contributions

By contributing you agree that your text is released under CC0-1.0, the licence of this
repository.
