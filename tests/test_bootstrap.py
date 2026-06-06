"""
test_bootstrap module.

Tests for the EnvDirBootstrap class.

:author: Ronaldo Webb
:since: 1.0.0
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from env_dir_bootstrap.bootstrap import EnvDirBootstrap


class TestEnvDirBootstrap:
    """Test suite for :class:`~env_dir_bootstrap.bootstrap.EnvDirBootstrap`."""

    # ------------------------------------------------------------------
    # __init__
    # ------------------------------------------------------------------

    def test_init_stores_params(self) -> None:
        """Constructor stores all three parameters as private attributes."""
        instance = EnvDirBootstrap("MY_VAR", ["a.txt", "b/"], "my_package")
        assert instance._env_var == "MY_VAR"  # pylint: disable=protected-access
        assert instance._resources == (
            "a.txt",
            "b/",
        )  # pylint: disable=protected-access
        assert instance._package == "my_package"  # pylint: disable=protected-access

    # ------------------------------------------------------------------
    # setup()
    # ------------------------------------------------------------------

    def test_setup_noop_when_env_var_unset(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """setup() is a no-op when the environment variable is not set."""
        monkeypatch.delenv("MY_DIR", raising=False)
        instance = EnvDirBootstrap("MY_DIR", ["config.yaml"], "my_package")
        instance.setup()
        assert not (tmp_path / "config.yaml").exists()

    def test_setup_skips_existing_resources_when_dir_already_exists(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """setup() does not overwrite resources that already exist in the target."""
        target = tmp_path / "existing"
        target.mkdir()
        sentinel = target / "sentinel.txt"
        sentinel.write_text("hello", encoding="utf-8")
        config = target / "config.yaml"
        config.write_text("original", encoding="utf-8")
        monkeypatch.setenv("MY_DIR", str(target))
        instance = EnvDirBootstrap("MY_DIR", ["config.yaml"], "my_package")
        instance.setup()
        assert sentinel.read_text(encoding="utf-8") == "hello"
        assert config.read_text(encoding="utf-8") == "original"

    def test_setup_copies_missing_resources_when_dir_already_exists(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """setup() copies missing resources even when the target directory already exists."""
        target = tmp_path / "existing"
        target.mkdir()
        monkeypatch.setenv("MY_DIR", str(target))
        mock_ref = MagicMock()
        mock_ref.is_file.return_value = True
        mock_ref.is_dir.return_value = False
        mock_ref.read_bytes.return_value = b"new-content"
        mock_files = MagicMock()
        mock_files.joinpath.return_value = mock_ref
        with patch("importlib.resources.files", return_value=mock_files):
            instance = EnvDirBootstrap("MY_DIR", ["config.yaml"], "my_package")
            instance.setup()
        assert (target / "config.yaml").read_bytes() == b"new-content"

    def test_setup_creates_dir_and_copies_file_resource(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """setup() creates the directory and copies a file resource into it."""
        target = tmp_path / "bootstrap_dir"
        monkeypatch.setenv("MY_DIR", str(target))
        mock_ref = MagicMock()
        mock_ref.is_file.return_value = True
        mock_ref.is_dir.return_value = False
        mock_ref.read_bytes.return_value = b"file-content"
        mock_files = MagicMock()
        mock_files.joinpath.return_value = mock_ref
        with patch("importlib.resources.files", return_value=mock_files):
            instance = EnvDirBootstrap("MY_DIR", ["config.yaml"], "my_package")
            instance.setup()
        assert target.is_dir()
        assert (target / "config.yaml").read_bytes() == b"file-content"

    def test_setup_creates_dir_and_copies_dir_resource_recursively(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """setup() recursively copies a directory resource into the target."""
        target = tmp_path / "bootstrap_dir"
        monkeypatch.setenv("MY_DIR", str(target))
        mock_nested_file = MagicMock()
        mock_nested_file.name = "nested.txt"
        mock_nested_file.is_dir.return_value = False
        mock_nested_file.read_bytes.return_value = b"nested-content"
        mock_dir_ref = MagicMock()
        mock_dir_ref.is_file.return_value = False
        mock_dir_ref.is_dir.return_value = True
        mock_dir_ref.iterdir.return_value = [mock_nested_file]
        mock_files = MagicMock()
        mock_files.joinpath.return_value = mock_dir_ref
        with patch("importlib.resources.files", return_value=mock_files):
            instance = EnvDirBootstrap("MY_DIR", ["templates"], "my_package")
            instance.setup()
        assert (target / "templates" / "nested.txt").read_bytes() == b"nested-content"

    # ------------------------------------------------------------------
    # resolve()
    # ------------------------------------------------------------------

    def test_resolve_returns_path_when_env_var_set_and_file_exists(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """resolve() returns the correct Path when the file is present."""
        target = tmp_path / "bootstrap_dir"
        target.mkdir()
        (target / "config.yaml").write_text("key: value", encoding="utf-8")
        monkeypatch.setenv("MY_DIR", str(target))
        instance = EnvDirBootstrap("MY_DIR", [], "my_package")
        result = instance.resolve("config.yaml")
        assert result == target.resolve() / "config.yaml"

    def test_resolve_raises_when_env_var_set_and_path_missing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """resolve() raises FileNotFoundError when the path is absent."""
        target = tmp_path / "bootstrap_dir"
        target.mkdir()
        monkeypatch.setenv("MY_DIR", str(target))
        instance = EnvDirBootstrap("MY_DIR", [], "my_package")
        with pytest.raises(FileNotFoundError):
            instance.resolve("nonexistent.yaml")

    def test_resolve_falls_back_to_package_resource_when_env_var_unset(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """resolve() returns the package resource path when env var is unset."""
        monkeypatch.delenv("MY_DIR", raising=False)
        mock_ref = MagicMock()
        mock_ref.is_file.return_value = True
        mock_ref.is_dir.return_value = False
        mock_ref.__str__ = lambda _self: "/mock/path/config.yaml"
        mock_files = MagicMock()
        mock_files.joinpath.return_value = mock_ref
        with patch("importlib.resources.files", return_value=mock_files):
            instance = EnvDirBootstrap("MY_DIR", [], "my_package")
            result = instance.resolve("config.yaml")
        assert result == Path("/mock/path/config.yaml")

    def test_resolve_raises_when_env_var_unset_and_resource_missing(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """resolve() raises FileNotFoundError when the package resource is missing."""
        monkeypatch.delenv("MY_DIR", raising=False)
        mock_ref = MagicMock()
        mock_ref.is_file.return_value = False
        mock_ref.is_dir.return_value = False
        mock_files = MagicMock()
        mock_files.joinpath.return_value = mock_ref
        with patch("importlib.resources.files", return_value=mock_files):
            instance = EnvDirBootstrap("MY_DIR", [], "my_package")
            with pytest.raises(FileNotFoundError):
                instance.resolve("nonexistent.yaml")
