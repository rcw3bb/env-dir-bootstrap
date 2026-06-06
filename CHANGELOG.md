# Changelog

## 1.0.0 - 2026-04-25

### Added

- Initial project setup with Poetry and PEP 621 configuration.
- `EnvDirBootstrap` class in `bootstrap` module — bootstraps a directory from distribution package resources driven by an environment variable.
  - `setup()` — creates the target directory and copies any resources not already present; returns immediately (no-op) when the environment variable is unset; individual resources that already exist in the target directory are left untouched.
  - `resolve()` — returns the path to a named resource under the bootstrapped directory; raises `FileNotFoundError` if the resource does not exist. Falls back to locating the resource directly within the package when the environment variable is unset.
- `env_dir_bootstrap` package exposing `EnvDirBootstrap` as its public API.
