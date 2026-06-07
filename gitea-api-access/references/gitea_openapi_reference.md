# Gitea OpenAPI Reference

This reference is distilled from the Gitea Swagger 2.0 document exposed by an example instance at `/swagger.v1.json`. The observed spec was Gitea API version `1.24.6`, with `basePath: /api/v1` and `schemes: https,http`. Treat endpoint availability as instance-version dependent and verify against the target instance when precision matters.

## Instance Discovery

- Local HTTPS remote: `https://host/owner/repo.git` -> `https://host/api/v1`.
- Local HTTPS remote with subpath: `https://host/gitea/owner/repo.git` -> `https://host/gitea/api/v1`.
- SSH scp remote: `git@host:owner/repo.git` -> normally `https://host/api/v1`.
- Use `GET /version` to verify the resolved base before authenticated calls.
- If an instance is mounted under a custom path and remote parsing is ambiguous, ask for or infer the explicit API base.

## Authentication

Preferred token auth:

```http
Authorization: token <token>
```

OpenAPI security schemes observed:

- `AuthorizationHeaderToken`: API key in the `Authorization` header; token must be prepended with `token `.
- `BasicAuth`: HTTP Basic auth.
- `TOTPHeader`: `X-GITEA-OTP`; only with BasicAuth when two-factor auth is enabled.
- `SudoHeader`: `Sudo`; admin-only sudo as another user.
- `AccessToken` query param and `Token` query param are marked deprecated in the observed spec.

## Pagination And Filtering

Many list endpoints accept `page` and `limit`. Include them explicitly for repeatable results. Common filters include `state`, `type`, `sort`, and `q`, depending on endpoint.

## Common Endpoints

Use paths relative to `<api_base>`.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/version` | Return Gitea application version |
| GET | `/user` | Return authenticated user |
| GET | `/repos/{owner}/{repo}` | Get repository metadata |
| PATCH | `/repos/{owner}/{repo}` | Edit repository properties |
| DELETE | `/repos/{owner}/{repo}` | Delete repository |
| GET | `/repos/{owner}/{repo}/branches` | List branches |
| POST | `/repos/{owner}/{repo}/branches` | Create branch |
| GET | `/repos/{owner}/{repo}/branches/{branch}` | Get one branch |
| GET | `/repos/{owner}/{repo}/commits` | List commits |
| GET | `/repos/{owner}/{repo}/commits/{ref}/status` | Combined commit status |
| GET | `/repos/{owner}/{repo}/commits/{ref}/statuses` | Commit status list |
| GET | `/repos/{owner}/{repo}/issues` | List repository issues |
| POST | `/repos/{owner}/{repo}/issues` | Create issue |
| GET | `/repos/{owner}/{repo}/pulls` | List pull requests |
| POST | `/repos/{owner}/{repo}/pulls` | Create pull request |
| GET | `/repos/{owner}/{repo}/contents` | Get root contents |
| GET | `/repos/{owner}/{repo}/contents/{filepath}` | Get file or directory contents metadata |
| POST | `/repos/{owner}/{repo}/contents/{filepath}` | Create file |
| PUT | `/repos/{owner}/{repo}/contents/{filepath}` | Update file |
| DELETE | `/repos/{owner}/{repo}/contents/{filepath}` | Delete file |
| GET | `/repos/{owner}/{repo}/raw/{filepath}` | Get raw file |
| GET | `/repos/{owner}/{repo}/releases` | List releases |
| POST | `/repos/{owner}/{repo}/releases` | Create release |
| GET | `/repos/{owner}/{repo}/statuses/{sha}` | List statuses for commit SHA |
| POST | `/repos/{owner}/{repo}/statuses/{sha}` | Create commit status |
| GET | `/repos/{owner}/{repo}/actions/workflows` | List Actions workflows |
| GET | `/repos/{owner}/{repo}/actions/workflows/{workflow_id}` | Get workflow |
| POST | `/repos/{owner}/{repo}/actions/workflows/{workflow_id}/dispatches` | Dispatch workflow |
| GET | `/repos/{owner}/{repo}/actions/runs/{run}/artifacts` | List run artifacts |
| GET | `/repos/{owner}/{repo}/actions/jobs/{job_id}/logs` | Fetch job logs |

## File Contents API Notes

The contents API returns JSON metadata. File content is generally base64 encoded. For raw bytes or text, prefer `/repos/{owner}/{repo}/raw/{filepath}`.

For create/update/delete file operations, use the OpenAPI schema from the target instance if available; required fields vary by operation, but commonly include branch, message, content, committer/author metadata, and SHA for updates/deletes.

## Curl Patterns

```bash
curl -fsS "$API_BASE/version"
curl -fsS -H "Authorization: token $TOKEN" "$API_BASE/user"
curl -fsS -H "Authorization: token $TOKEN" "$API_BASE/repos/$OWNER/$REPO/issues?state=open&page=1&limit=50"
curl -fsS -H "Authorization: token $TOKEN" "$API_BASE/repos/$OWNER/$REPO/raw/path/to/file.ts?ref=main"
```

For JSON request bodies:

```bash
curl -fsS \
  -X POST \
  -H "Authorization: token $TOKEN" \
  -H "Content-Type: application/json" \
  --data '{"title":"Example","body":"Created through the Gitea API"}' \
  "$API_BASE/repos/$OWNER/$REPO/issues"
```

## Safety

- Prefer local Git for local state and Gitea API for server-side objects such as issues, PRs, releases, statuses, Actions, and repository metadata.
- Confirm instance and repo before any mutation.
- Do not expose or store access tokens.
- Use OpenAPI from the target instance (`<instance>/swagger.v1.json`) for exact write schemas when doing mutations on an unfamiliar Gitea version.
