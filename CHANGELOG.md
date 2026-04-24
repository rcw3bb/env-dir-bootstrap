# Changelog

## 1.0.0 - 2026-04-25

### Added

- Initial project setup with Poetry and PEP 621 configuration.
- `EnvDirBootstrap` class in `bootstrap` module — bootstraps a directory from distribution package resources driven by an environment variable.
  - `setup()` — creates the target directory and copies configured resources on first run; no-op if the directory already exists or the environment variable is unset.
  - `resolve()` — returns the path to a named resource under the bootstrapped directory, falling back to the package resource when the environment variable is unset.
- `env_dir_bootstrap` package with `util` module providing `setup_logger`.
- Logging configuration via `logging.ini` writing to `env_dir_bootstrap.log`.
- Pylint, Black, Pytest, and Pytest-Cov as development dependencies.
