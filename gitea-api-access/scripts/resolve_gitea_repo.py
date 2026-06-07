#!/usr/bin/env python3
"""Resolve Gitea instance and repository metadata from a local Git checkout."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from urllib.parse import quote, urlparse


SSH_SCP_RE = re.compile(r"^(?:(?P<user>[^@/:]+)@)?(?P<host>[^/:]+):(?P<path>.+)$")


def run_git(repo_path: str, args: list[str]) -> str:
    result = subprocess.run(
        ["git", "-C", repo_path, *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode != 0:
        raise SystemExit(result.stderr.strip() or "git command failed")
    return result.stdout.strip()


def strip_git_suffix(path: str) -> str:
    path = path.strip("/")
    if path.endswith(".git"):
        path = path[:-4]
    return path.strip("/")


def parse_remote_url(remote_url: str, scheme_hint: str) -> dict[str, str]:
    parsed = urlparse(remote_url)
    if parsed.scheme in {"http", "https", "ssh", "git"} and parsed.hostname:
        path = strip_git_suffix(parsed.path)
        parts = [part for part in path.split("/") if part]
        if len(parts) < 2:
            raise SystemExit(f"remote URL does not include owner/repo path: {remote_url}")
        scheme = "https" if parsed.scheme in {"ssh", "git"} else parsed.scheme
        instance_path = "/" + "/".join(parts[:-2]) if len(parts) > 2 else ""
        instance_url = f"{scheme}://{parsed.hostname}{instance_path}"
        owner = parts[-2]
        repo = parts[-1]
        return {
            "instance_url": instance_url.rstrip("/"),
            "owner": owner,
            "repo": repo,
        }

    match = SSH_SCP_RE.match(remote_url)
    if match:
        path = strip_git_suffix(match.group("path"))
        parts = [part for part in path.split("/") if part]
        if len(parts) < 2:
            raise SystemExit(f"remote URL does not include owner/repo path: {remote_url}")
        instance_path = "/" + "/".join(parts[:-2]) if len(parts) > 2 else ""
        return {
            "instance_url": f"{scheme_hint}://{match.group('host')}{instance_path}".rstrip("/"),
            "owner": parts[-2],
            "repo": parts[-1],
        }

    raise SystemExit(f"unsupported remote URL format: {remote_url}")


def token_env_name(instance_url: str) -> str:
    host = urlparse(instance_url).hostname or instance_url
    safe = re.sub(r"[^A-Za-z0-9]+", "_", host).strip("_").upper()
    return f"{safe}_TOKEN" if safe.startswith("GITEA") else f"GITEA_{safe}_TOKEN"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Resolve Gitea API metadata from a local Git repository."
    )
    parser.add_argument("repo_path", nargs="?", default=".", help="Local Git checkout")
    parser.add_argument("--remote", default="origin", help="Git remote name")
    parser.add_argument(
        "--scheme-hint",
        default="https",
        choices=["https", "http"],
        help="Scheme to use when an SSH remote does not declare one",
    )
    args = parser.parse_args()

    repo_path = os.path.abspath(os.path.expanduser(args.repo_path))
    remote_url = run_git(repo_path, ["remote", "get-url", args.remote])
    resolved = parse_remote_url(remote_url, args.scheme_hint)
    api_base = f"{resolved['instance_url']}/api/v1"
    owner_path = quote(resolved["owner"], safe="")
    repo_path_part = quote(resolved["repo"], safe="")
    output = {
        "repo_path": repo_path,
        "remote": args.remote,
        "remote_url": remote_url,
        "instance_url": resolved["instance_url"],
        "api_base": api_base,
        "owner": resolved["owner"],
        "repo": resolved["repo"],
        "encoded_owner": owner_path,
        "encoded_repo": repo_path_part,
        "repo_api_url": f"{api_base}/repos/{owner_path}/{repo_path_part}",
        "token_env_candidates": [token_env_name(resolved["instance_url"]), "GITEA_TOKEN"],
    }
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
