# Skill or Skip? Learning Selective Skill Invocation in Agentic Tasks via Dual-Granularity Preference Learning

**Findings of [EMNLP 2026](https://2026.emnlp.org/)**

When should an agent skip a relevant skill? SelSkill studies how agents learn to make that decision from preferences over individual steps and complete trajectories.

<p align="center">
  <img src="figures/motivation.png" alt="When an agent should use or skip a skill" width="420">
</p>

## Skill library

The four [PopQA skills](popqa/skills) illustrate how a skill describes both what it does and when to use it. For example, [lookup_geography](popqa/skills/lookup_geography.md) suggests looking up an unfamiliar place while skipping retrieval for a well-known capital.

[Skill utilities](shared/skill_utils.py) read these Markdown files and build a single `Skill` function definition. Run this example from the repository root with Python 3.9+ and the standard library:

```python
from shared.skill_utils import load_skills, build_skill_tool_schema

skills = load_skills("popqa/skills")
print(skills["lookup_geography"]["when_to_use"])
tool = build_skill_tool_schema(skills)
print(sorted(tool["function"]["parameters"]["properties"]["skill"]["enum"]))
```

The loader expects the simple header format in the examples (one field per line, delimited by `---`). It reads the top-level Markdown files in one directory. Pass a nonempty collection with at least one user-invocable skill to the schema builder.

This example covers skill loading and tool definitions. Retrieval, model training and evaluation are outside the scope of this release.

Run the tests with `python3 -m unittest discover -s tests`.
