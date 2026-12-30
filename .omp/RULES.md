1. Never lower `fail_under`, add ignores to the ruff or ty config, or move a test behind the `integration` marker to get `./check.sh` green.
2. `backend/openapi.json` is generated from the FastAPI app. Never hand-edit it; run `make gen` and commit the result.
3. A merged migration is immutable; fix forward with a new one.
4. Never run `make reset` or delete Docker volumes without asking.
5. Add dependencies with `uv add --directory backend` and commit `uv.lock`. No real credentials in the repo; `infra/dev/` holds fake ones.
