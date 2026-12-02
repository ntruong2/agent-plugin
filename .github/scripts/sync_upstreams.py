#!/usr/bin/env python3
"""Pin every GitHub-sourced plugin in .claude-plugin/marketplace.json to the newest upstream commit
that touched its skills, give the vendored Vite plugin a version derived from its upstream commit
when its files changed, and bump the patch version of each plugin named with --bump (one that ships
a vendored skill, such as agent-plugin with img2threejs) in marketplace.json and its plugin.json.
A new pin or version changes marketplace.json, which is what carries an upstream update to claude.ai.

Usage: sync_upstreams.py [--vite-changed] [--bump NAME ...]   (GITHUB_TOKEN is used for the GitHub API when set)
"""
import json
import os
import posixpath
import sys
import urllib.parse
import urllib.request

MARKETPLACE = ".claude-plugin/marketplace.json"
VITE_COMMIT = "plugins/vite/UPSTREAM_COMMIT"


def latest_commit(repo, path):
    """The newest commit on the default branch of ``repo`` that touched ``path`` (all files if None)."""
    query = {"per_page": "1"}
    if path:
        query["path"] = path
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/commits?{urllib.parse.urlencode(query)}",
                                 headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        commits = json.load(resp)
    if not commits:
        raise RuntimeError(f"{repo}: no commit found for path {path!r}")
    return commits[0]["sha"]


def skills_root(entry):
    """The deepest folder holding every skill the entry lists, or None for the whole repository."""
    paths = [posixpath.normpath(p.lstrip("./") or ".") for p in entry.get("skills", [])]
    if not paths:
        return None
    root = posixpath.commonpath(paths)
    return None if root in ("", ".") else root


def bump_patch(version):
    """0.8.0 -> 0.8.1 (a missing or non-numeric version starts at 0.0.1)."""
    parts = (version or "0.0.0").split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        return "0.0.1"
    return f"{parts[0]}.{parts[1]}.{int(parts[2]) + 1}"


def update(marketplace, vite_changed, fetch=latest_commit, vite_commit=None, bump=()):
    """Apply the pins in place; return a list of human-readable changes."""
    changes = []
    for entry in marketplace["plugins"]:
        source = entry.get("source")
        if isinstance(source, dict) and source.get("source") == "github":
            sha = fetch(source["repo"], skills_root(entry))
            if source.get("sha") != sha:
                changes.append(f"{entry['name']}: {source['repo']} {sha[:12]}")
                source["sha"] = sha
        elif entry["name"] == "vite" and vite_changed and vite_commit:
            version = f"0.0.0-g{vite_commit[:12]}"
            if entry.get("version") != version:
                changes.append(f"vite: antfu/skills {vite_commit[:12]}")
                entry["version"] = version
        if entry["name"] in bump:
            entry["version"] = bump_patch(entry.get("version"))
            changes.append(f"{entry['name']}: version {entry['version']} (vendored skill updated)")
    return changes


def main():
    with open(MARKETPLACE, encoding="utf-8") as f:
        marketplace = json.load(f)
    vite_commit = None
    if os.path.exists(VITE_COMMIT):
        with open(VITE_COMMIT, encoding="utf-8") as f:
            vite_commit = f.read().strip()
    args = sys.argv[1:]
    bump = {args[i + 1] for i, a in enumerate(args[:-1]) if a == "--bump"}
    changes = update(marketplace, "--vite-changed" in args, vite_commit=vite_commit, bump=bump)
    versions = {e["name"]: e.get("version") for e in marketplace["plugins"]}
    for name in bump:
        path = f"plugins/{name}/.claude-plugin/plugin.json"
        with open(path, encoding="utf-8") as f:
            plugin = json.load(f)
        plugin["version"] = versions[name]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(plugin, f, indent=2, ensure_ascii=False)
            f.write("\n")
    with open(MARKETPLACE, "w", encoding="utf-8") as f:
        json.dump(marketplace, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("\n".join(changes) if changes else "no upstream changes")


if __name__ == "__main__":
    main()
