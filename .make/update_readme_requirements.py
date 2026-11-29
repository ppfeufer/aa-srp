#!/usr/bin/env python3

"""
This script updates the README.md file with the requirements section based on the pyproject.toml file.
It looks for the markers <!-- requirements:generated:start --> and <!-- requirements:generated:end -->
to replace the content in between with the generated requirements table.
If the markers are not found, it will insert the requirements section before the "## Installation" heading or at the end of the README.md file if the heading is not present.
"""

# Standard Library
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PYPROJECT_FILE = ROOT / "pyproject.toml"
README_FILE = ROOT / "README.md"
START_MARKER = "<!-- requirements:generated:start -->"
END_MARKER = "<!-- requirements:generated:end -->"

# Mapping of known package names to their display names
DEPENDENCY_NAMES = {
    "allianceauth": "Alliance Auth",
    "django-ckeditor-5": "Django CKEditor 5",
    "django-esi": "Django ESI",
    "django-eveonline-sde": "Django EVEOnline SDE",
}


def dependency_name(requirement: str) -> tuple[str, str, str]:
    """
    Extracts the package name and version constraint from a requirement string.
    It also maps known package names to their display names using the DEPENDENCY_NAMES dictionary.

    :param requirement:
    :return:
    """

    match = re.match(r"^([A-Za-z0-9_.-]+)(.*)$", requirement.strip())

    if not match:
        return requirement, "", requirement

    package_name = match.group(1)
    constraint = match.group(2).strip()
    display_name = DEPENDENCY_NAMES.get(package_name.lower(), package_name)

    return display_name, constraint, package_name


def generated_block(project: dict) -> str:
    """
    Generates a markdown block for the requirements section based on the project metadata.

    :param project:
    :return:
    """

    python_requirement = project.get("requires-python")
    dependencies = project.get("dependencies", [])

    # Sort dependencies to ensure that Alliance Auth dependencies are listed first
    allianceauth_dependencies = [
        requirement
        for requirement in dependencies
        if re.match(r"^allianceauth(?:\b|[<=>~!])", requirement.strip(), re.IGNORECASE)
    ]
    other_dependencies = [
        requirement
        for requirement in dependencies
        if not re.match(
            r"^allianceauth(?:\b|[<=>~!])", requirement.strip(), re.IGNORECASE
        )
    ]
    dependencies = allianceauth_dependencies + other_dependencies

    lines = [START_MARKER, "", '## Requirements<a name="requirements"></a>', ""]
    lines.extend(
        [
            "> [!NOTE]",
            ">",
            "> All requirements except Python are installed or updated automatically if needed.",
            ">",
            "> If the required Alliance Auth version is higher than your installed version, update Alliance Auth manually first to prevent issues.",
            "",
            "| Requirement | Version constraint |",
            "| --- | --- |",
        ]
    )

    if python_requirement:
        lines.append(f"| Python | `{python_requirement}` |")

    for requirement in dependencies:
        name, constraint, package_name = dependency_name(requirement)
        linked_name = f"[{name}](https://pypi.org/project/{package_name}/)"

        if constraint:
            lines.append(f"| {linked_name} | `{constraint}` |")
        else:
            lines.append(f"| {linked_name} | — |")

    lines.extend(["", END_MARKER])

    return "\n".join(lines)


def update_readme(readme: str, block: str) -> str:
    """
    Updates the README.md content by replacing or inserting the requirements section.

    :param readme:
    :param block:
    :return:
    """

    start = readme.find(START_MARKER)
    end = readme.find(END_MARKER)

    if start != -1 and end != -1 and end > start:
        end += len(END_MARKER)

        return readme[:start] + block + readme[end:]

    installation_heading = '## Installation<a name="installation"></a>'
    insertion = block + "\n\n"

    if installation_heading in readme:
        return readme.replace(
            installation_heading,
            insertion + installation_heading,
            1,
        )

    if readme and not readme.endswith("\n"):
        readme += "\n"

    return readme + "\n" + insertion


def main() -> None:
    """
    Main function to update the README.md file with the requirements section based on pyproject.toml.

    :return:
    """

    with PYPROJECT_FILE.open("rb") as pyproject:
        data = tomllib.load(pyproject)

    project = data.get("project", {})
    readme = README_FILE.read_text(encoding="utf-8")
    updated = update_readme(readme, generated_block(project))

    if updated != readme:
        README_FILE.write_text(updated, encoding="utf-8")

    print("Updated README.md Requirements section from pyproject.toml")


if __name__ == "__main__":
    main()
