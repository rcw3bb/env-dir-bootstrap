## Purpose

`env-dir-bootstrap` (v1.0.0) is a Python library that bootstraps a directory from a distribution package into a path driven by an environment variable. On first run the directory is created and files are copied once from the package; subsequent runs leave the directory untouched. Stack: Python ≥3.14, Poetry 2.2 (PEP 621), Black, Pylint (10/10), Pytest + Pytest-Cov. Author: Ronaldo Webb <ron@ronella.xyz>.

Run tests with coverage: `poetry run pytest --cov=env_dir_bootstrap tests --cov-report html`
Format + lint: `poetry run black env_dir_bootstrap; poetry run pylint env_dir_bootstrap`
Add dependencies: `poetry add <pkg>` / `poetry add --dev <pkg>`

## Tree

- env_dir_bootstrap/ — main package (all new modules go here)
- env_dir_bootstrap/__init__.py — package entry point; exports `EnvDirBootstrap`
- env_dir_bootstrap/bootstrap.py — `EnvDirBootstrap` class for env-var-driven directory bootstrapping
- env_dir_bootstrap/util.py — `setup_logger()` utility backed by logging.ini
- tests/ — pytest suite mirroring the package structure
- tests/__init__.py — test package marker
- tests/test_bootstrap.py — tests for `EnvDirBootstrap`
- .pylintrc — Pylint config (gist-sourced; do not edit manually)
- logging.ini — file-based logging config; log file → `env_dir_bootstrap.log`
- pyproject.toml — PEP 621 metadata + Poetry group dependencies
- poetry.lock — locked dependency manifest (committed to VCS)
- CHANGELOG.md — version history
- README.md — project documentation
- .gitignore — excludes IDE files, `__pycache__`, `.env`, `*.log`, `.venv`
- .gitattributes — enforces LF line endings for non-Windows files
- .github/workflows/tests.yml — Tests: pylint (10/10), pytest ≥90% coverage

## Rules

- Before adding any new module, place it in `env_dir_bootstrap/` and add a matching `test_*.py` in `tests/`.
- Use relative imports within `env_dir_bootstrap/`.
- Add docstrings to every module, class, and method; include `:author: Ronaldo Webb` and `:since: 1.0.0` (or current version for new symbols in later releases).
- Use type hints on all arguments and return types; prefer `collections.abc` over deprecated `typing` types.
- Follow SOLID, DRY, composition-over-inheritance, and dependency injection; decompose large methods into smaller private helpers; prefix private/protected members with `_`.
- Name conventions: `snake_case` for functions/variables, `PascalCase` for classes, `UPPER_CASE` for constants. Prefix private/protected members with `_`.
- Decompose large methods into smaller private methods.
- Never bypass `poetry` — use `poetry add` / `poetry add --dev` to manage dependencies.
- Keep version numbers consistent across `AGENTS.md`, `pyproject.toml`, `README.md`, and `env_dir_bootstrap/__init__.py` (`__version__`). Update all four together on every version bump.- Only add inline comments when the code is not self-explanatory.
- When using `.env` files for environment variables, use `python-dotenv`.
- Maintain ≥80% test coverage; mirror package structure in `tests/`.
- Linter must score 10/10; format before linting.
- Never modify `pyproject.toml` dependency sections without using `poetry add` / `poetry remove`.
- Never modify `logging.ini` or `.pylintrc` without my approval.
- When you create or discover new files, update the Tree above.

## Note-taking

- After each task, log any correction, preference, or pattern learned.
- Write to the matching section; if none fits, append to Rules above. One dated line, plain language.
  e.g. "Always use `collections.abc.Callable` instead of `typing.Callable` (learned 4/25/2026)"
- 3+ related notes on the same topic → create a `docs/` context file, move notes there, and update the Tree.