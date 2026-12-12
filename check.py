#!/usr/bin/env python3
"""Checks apps.yaml: the shape of the file, and that each entry names a
public repository on github.com that is not archived."""

import json
import os
import re
import sys
import urllib.error
import urllib.request

import yaml

REPO = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?/[A-Za-z0-9._-]{1,100}$")


def lookup(repo):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "cpecontainers-index"},
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def main():
    with open("apps.yaml", encoding="utf-8") as handle:
        document = yaml.safe_load(handle)

    errors = []
    if not isinstance(document, dict) or set(document) != {"apiVersion", "kind", "apps"}:
        sys.exit("apps.yaml must hold apiVersion, kind and apps, and nothing else")
    if document["apiVersion"] != "cpecontainers.io/v1alpha1" or document["kind"] != "Index":
        errors.append("apiVersion must be cpecontainers.io/v1alpha1 and kind must be Index")

    apps = document["apps"]
    if not isinstance(apps, list):
        sys.exit("apps must be a list")

    repos = []
    for position, entry in enumerate(apps, start=1):
        if not isinstance(entry, dict) or set(entry) != {"repo"} or not isinstance(entry["repo"], str):
            errors.append(f"entry {position}: must be exactly 'repo: owner/name'")
            continue
        repo = entry["repo"]
        if not REPO.match(repo) or repo.endswith(("/.", "/..")):
            errors.append(
                f"entry {position}: {repo!r} is not owner/name. "
                "Entries are repositories on github.com, written without the host."
            )
            continue
        repos.append(repo)

    lowered = [repo.lower() for repo in repos]
    for repo in sorted({r for r in lowered if lowered.count(r) > 1}):
        errors.append(f"{repo} is listed more than once")
    if lowered != sorted(lowered):
        errors.append("entries must be in alphabetical order")

    if not errors:
        for repo in repos:
            found = lookup(repo)
            if found is None or found.get("private"):
                errors.append(f"{repo}: no public repository of that name on github.com")
            elif found.get("archived"):
                errors.append(f"{repo}: the repository is archived")
            elif found.get("full_name") != repo:
                errors.append(f"{repo}: the repository is now {found.get('full_name')}; list it by that name")

    for error in errors:
        print(f"::error file=apps.yaml::{error}")
    if errors:
        sys.exit(1)
    print(f"Entries checked: {len(repos)}. All are public repositories on github.com.")


if __name__ == "__main__":
    main()
