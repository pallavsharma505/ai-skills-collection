---
name: gitea-api-access
description: Work with Gitea instances through the REST API, including deriving the correct Gitea base URL, owner, and repository from a local Git remote; reading repository metadata, issues, pull requests, branches, commits, files, releases, statuses, and Actions runs; and making authenticated curl/API calls. Use when a task mentions Gitea, gitea.squanto.app, git.setuconnect.com, a self-hosted Git remote that looks like Gitea, or asks to inspect/manage a repo via its API rather than only local Git.
---

# Gitea API Access

## Core Rule

Generalize from the current repository or explicit instance. Do not hardcode `https://gitea.squanto.app`; it is only an example instance. For a local checkout, derive the instance from `git remote get-url origin` unless the user provides another remote or API base.

Use the bundled resolver first:

```bash
python3 ~/.codex/skills/gitea-api-access/scripts/resolve_gitea_repo.py /path/to/repo
```

It returns JSON with `instance_url`, `api_base`, `owner`, `repo`, `remote_url`, and a suggested token environment variable name.

## Workflow

1. Resolve the target:
   - If the user gives a local repo path, run the resolver.
   - If already inside a repo, use `.`.
   - If the user gives an instance URL and owner/repo directly, use those values.
   - For SSH remotes such as `git@example.com:org/repo.git`, infer `https://example.com` as the instance URL unless local evidence says otherwise.

2. Verify the instance:
   - Gitea API base is normally `<instance_url>/api/v1`.
   - Check reachability with `GET /version` before deeper calls when network access is available.
   - If the instance has a custom subpath, prefer the `api_base` the user supplies; otherwise use the resolver result.

3. Authenticate safely:
   - Prefer `Authorization: token $TOKEN`.
   - Never put tokens in query strings unless an old server requires it.
   - Never print tokens in final answers or logs.
   - Look for token env vars in this order: explicit user-provided variable, resolver suggestion such as `GITEA_SQUANTO_APP_TOKEN`, then generic `GITEA_TOKEN`.
   - Use `Sudo: username` only when the user explicitly requests admin sudo behavior.

4. Call the API:
   - Use `curl -fsS` or a small script with structured JSON parsing.
   - URL-encode path parameters when owner, repo, branch, or filepath may contain special characters.
   - Preserve pagination with `page` and `limit`; default Gitea list endpoints are paginated.
   - For write operations, confirm the target instance/repo and use the specific method/body from the OpenAPI reference.

5. Report results:
   - Include the instance URL and repo slug used.
   - For mutations, include the endpoint and object changed, not credentials.
   - If auth fails, distinguish missing token, invalid token, insufficient permission, and wrong instance/repo when possible.

## Common Commands

```bash
# Resolve from a checkout
python3 ~/.codex/skills/gitea-api-access/scripts/resolve_gitea_repo.py ~/Projects/Squanto/webapi

# Version check
curl -fsS "$API_BASE/version"

# Authenticated current user
curl -fsS -H "Authorization: token $GITEA_TOKEN" "$API_BASE/user"

# Repository metadata
curl -fsS -H "Authorization: token $GITEA_TOKEN" "$API_BASE/repos/$OWNER/$REPO"

# List pull requests
curl -fsS -H "Authorization: token $GITEA_TOKEN" "$API_BASE/repos/$OWNER/$REPO/pulls?state=open&page=1&limit=50"
```

## References

Read `references/gitea_openapi_reference.md` when endpoint names, payload fields, authentication schemes, pagination, or common repository paths are needed. It is distilled from the Gitea Swagger/OpenAPI document at `/swagger.v1.json` from the example Squanto instance, but written for any compatible Gitea instance.
