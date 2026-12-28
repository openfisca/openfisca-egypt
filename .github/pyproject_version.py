"""Print the package version declared in pyproject.toml (used by is-version-number-acceptable.sh)."""

import re


def package_version() -> str:
    with open("./pyproject.toml", encoding="utf-8") as file:
        content = file.read()
    found = re.search(r'^version\s*=\s*"([\d.]*)"', content, re.MULTILINE)
    if not found:
        raise SystemExit("Package version not found in pyproject.toml")
    return found.group(1)


if __name__ == "__main__":
    print(package_version())  # noqa: T201
