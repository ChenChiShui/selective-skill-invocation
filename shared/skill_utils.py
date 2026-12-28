from pathlib import Path
from typing import Dict, Tuple


def parse_frontmatter(content: str) -> Tuple[dict, str]:
    fields = {}
    body = content
    if content.startswith("---"):
        end = content.find("---", 3)
        if end != -1:
            fm_text = content[3:end]
            body = content[end + 3:].strip()
            for line in fm_text.splitlines():
                line = line.strip()
                if ":" not in line:
                    continue
                key, _, val = line.partition(":")
                key, val = key.strip(), val.strip()
                if key in ("allowed-tools", "arguments"):
                    if val.startswith("[") and val.endswith("]"):
                        fields[key] = [v.strip() for v in val[1:-1].split(",") if v.strip()]
                    elif val:
                        fields[key] = [v.strip() for v in val.split(",") if v.strip()]
                    else:
                        fields[key] = []
                elif key in ("user-invocable", "disable-model-invocation"):
                    fields[key] = val.lower() not in ("false", "0", "no")
                else:
                    fields[key] = val
    return fields, body


def load_skills(skills_dir: str) -> Dict[str, dict]:
    skills = {}
    for path in Path(skills_dir).glob("*.md"):
        raw = path.read_text(encoding="utf-8").strip()
        fields, body = parse_frontmatter(raw)
        desc = fields.get("description", "")
        if not desc:
            for line in body.splitlines():
                line = line.strip().lstrip("#").strip()
                if line:
                    desc = line[:100]
                    break
        skills[path.stem] = {
            "fields": fields,
            "body": body,
            "base_dir": str(path.parent.resolve()),
            "description": desc,
            "when_to_use": fields.get("when-to-use") or fields.get("when_to_use", ""),
            "user_invocable": fields.get("user-invocable", True),
            "disable_model_invocation": fields.get("disable-model-invocation", False),
            "execution_mode": fields.get("execution-mode", "memory"),
            "arg_names": fields.get("arguments", []),
        }
    return skills


def build_skill_tool_schema(skills: Dict[str, dict]) -> dict:
    skill_names = [name for name, s in skills.items() if s.get("user_invocable", True)]
    skill_listing = "\n".join(
        f"- {name}: {s['description']}"
        + (f" — {s['when_to_use']}" if s.get('when_to_use') else "")
        for name, s in skills.items()
        if s.get("user_invocable", True)
    )
    return {
        "type": "function",
        "function": {
            "name": "Skill",
            "description": (
                "Invoke a skill to get step-by-step guidance or automatically execute a multi-step operation.\n"
                f"Available skills:\n{skill_listing}"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "skill": {
                        "type": "string",
                        "description": "Skill name to invoke.",
                        "enum": skill_names,
                    },
                    "args": {
                        "type": "string",
                        "description": "Optional arguments for the skill.",
                    },
                },
                "required": ["skill"],
            },
        },
    }
