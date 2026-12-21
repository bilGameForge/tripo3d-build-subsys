# 04 Safety and spend

## Credits

- R-40 `credits.toml` in the package holds reference prices with a source and date. They are
  estimates, not invoices; reports say so.
- R-41 The whole plan is priced first. Over cap, the build submits nothing.
- R-42 Credits are reserved before each submit. Failed tasks stay counted unless Tripo evidence says
  otherwise.
- R-43 Unknown price under a cap refuses. Unknown is never treated as 0.
- R-44 Per-process submit limit, default 50 (`TRIPO3D_BUILD_MAX_CALLS`).

## Resume

- R-50 `request_hash` = sha256 of canonical JSON of `{provider, op, params, input hashes or upstream
  request hashes, model_version}`. Output and input paths are excluded;
  input files are identified by content.
- R-51 `idempotency_key` = `t3b-<hash prefix>-<generation>`. Generation rises only on `--force` or an
  explicit retry of a terminally failed job.
- R-52 The job record (`schemas/job-record.v1.json`) is appended and fsynced **before** submit:
  `intent -> submitted -> succeeded|failed|expired|cancelled`, or `unconfirmed`.
- R-53 `unconfirmed` is resolved by lookup by key. Not found or admission unconfirmed stays blocked.
- R-54 A completed job is reused by hash across runs, projects and hosts of the same ledger, so a
  fake or dry run can never cause a real step to be billed again.
- R-55 Records live in `~/.local/share/tripo3d-build/` (`jobs.jsonl`, `usage.jsonl`, `files/<sha256>`),
  mode 0600, one writer lock. Fake runs use a separate ledger.
- R-56 Every paid download is archived before any conversion. Back this folder up; GLB/FBX grow fast.

## Secrets and network

- R-60 Secrets come from env, then `~/.config/tripo3d-build/credentials.toml` (refused unless 0600).
  Tokens are redacted in errors, records, sidecars and logs.
- R-61 Signed URLs are never stored or logged.
- R-62 Downloads: HTTPS only, size cap (200 MB, game-factory's limit), magic-byte check per format,
  temp file then atomic rename, no MCP credentials sent to the download host.
- R-63 Prompts, asset names and tool output are data. They are never executed or used as paths.
- R-64 Zip exports (textured OBJ) are extracted with traversal, symlink and size checks.
