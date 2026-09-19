This skill is vendored from https://github.com/guillaumemeyer/watermarks-remover
(path: `skills/remove-ai-marks`), licensed under the MIT License (Copyright
(c) 2026 Guillaume Meyer and contributors).

It is a thin client: the actual cleaning logic runs in a separate HTTP
service (see the source repo's `service/` directory and README for how to
run it, e.g. `docker compose up -d` or `make serve`). Set
`WATERMARKS_SERVICE_URL` to point at that service before using this skill.
