"""Give a generated project its own name and an empty history. Run by the task in copier.yml."""

import json
import re
import sys
from pathlib import Path


def main(template: Path, name: str, slug: str, description: str, author: str, owner: str) -> None:
    for source in template.rglob("*"):
        path = source.relative_to(template)
        if path.parts[0] == ".git" or path.name == "LICENSE" or not path.is_file():
            continue
        # A file that differs was there before, and the user chose to keep it.
        if path.read_bytes() != source.read_bytes():
            continue
        try:
            original = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        # Parts about the template itself, such as how to use it and how CI tests it.
        text = re.sub(r"[^\n]*template-only:start.*?template-only:end[^\n]*\n+", "", original, flags=re.DOTALL)
        match path.as_posix():
            case "CHANGELOG.md":
                text = ""
            case "README.md":
                text = f"# {name}\n\n{description}\n{text[text.index('\n## ') :]}"
            case "pyproject.toml":
                text = replace(text, r"^version = .*", 'version = "0.0.0"')
                text = replace(text, r"^description = .*", f"description = {toml_string(description)}")
                text = replace(text, r"^authors = .*", f"authors = [{{ name = {toml_string(author)} }}]")
            case "uv.lock":
                text = replace(text, r'(?<=^name = "fastapi-template"\n)version = .*', 'version = "0.0.0"')
            case "app/core/config.py":
                text = replace(text, r'default="\d+\.\d+\.\d+"', 'default="0.0.0"')
            case ".github/CODEOWNERS":
                text = replace(text, r"^\* @.*", f"* @{owner}")

        text = text.replace("FastAPI Template", name).replace("fastapi_template", slug.replace("-", "_"))
        # The skill catalog lists an unrelated skill named "fastapi-templates".
        text = re.sub(r"fastapi-template(?!s)", slug, text)
        if text != original:
            path.write_text(text, encoding="utf-8")


def toml_string(value: str) -> str:
    # TOML does not accept the surrogate pairs that JSON writes for characters such as emoji.
    return json.dumps(value, ensure_ascii=False)


def replace(text: str, pattern: str, value: str) -> str:
    """Replace exactly one match, so a changed template file fails here instead of keeping the template's value."""

    text, count = re.subn(pattern, lambda _: value, text, flags=re.MULTILINE)
    if count != 1:
        raise ValueError(f"Expected one match for {pattern!r}, found {count}")
    return text


if __name__ == "__main__":
    main(Path(sys.argv[1]), *sys.argv[2:])
