#!/usr/bin/env python3
"""Verify or refresh an Ada checkout's bundled copies of the agent skills."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUNDLES = {
    "adaengine-development": ".agents/skills",
    "ada-studio": "Editor/Sources/AdaEditor/Assets/AgentSkills",
}


def git_paths(checkout, *args):
    output = subprocess.check_output(["git", "-C", str(checkout), *args])
    return output.decode("utf-8").strip("\0").split("\0") if output else []


def content(path):
    return path.read_bytes().replace(b"\r\n", b"\n")


def sync(checkout, write):
    changed = {}
    errors = []
    for plugin, bundle in BUNDLES.items():
        source_root = ROOT / "plugins" / plugin / "skills"
        skill_dirs = sorted(skill.parent for skill in source_root.glob("*/SKILL.md"))
        if not skill_dirs:
            raise ValueError(f"No skills found in {source_root}")

        tracked = set(git_paths(checkout, "ls-files", "-z", "--", bundle))
        managed = set()
        for skill_dir in skill_dirs:
            for source in sorted(skill_dir.rglob("*")):
                if not source.is_file() or "__pycache__" in source.parts:
                    continue
                relative = Path(bundle) / source.relative_to(source_root)
                managed.add(relative.as_posix())
                target = checkout / relative
                if target.resolve() != target:
                    errors.append(f"Refusing a linked destination: {relative.as_posix()}")
                elif not target.exists() or content(source) != content(target):
                    if write and target.exists() and relative.as_posix() not in tracked:
                        errors.append(f"Untracked bundled file: {relative.as_posix()}")
                    else:
                        changed[relative.as_posix()] = source

        for path in sorted(tracked - managed):
            if len(Path(path).relative_to(bundle).parts) > 1:
                errors.append(f"Extra bundled file, review removal in Ada: {path}")

    if write and changed:
        # Refuse to overwrite local edits, including staged changes and untracked files.
        status = git_paths(
            checkout, "status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all",
            "--", *BUNDLES.values(),
        )
        dirty = {entry[3:] for entry in status}
        for path in sorted(changed.keys() & dirty):
            errors.append(f"Local changes to a bundled file: {path}")

    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1

    for path, source in changed.items():
        print(f"{'Updating' if write else 'Out of date'}: {path}")
        if write:
            target = checkout / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            shutil.copymode(source, target)
    if not changed:
        print("AdaEngine and Ada Studio skill bundles match.")
    return int(bool(changed) and not write)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Path to the Ada repository root")
    parser.add_argument("--write", action="store_true", help="Refresh the bundled copies")
    args = parser.parse_args()
    checkout = args.checkout.resolve()
    if not (checkout / ".specify" / "integration.json").is_file() or not (
        checkout / "Editor" / "Package.swift"
    ).is_file():
        parser.error(f"Expected an Ada repository checkout at {checkout}")
    try:
        return sync(checkout, args.write)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
