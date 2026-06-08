"""
bootstrap module.

Provides the EnvDirBootstrap class for bootstrapping a directory from
distribution package resources driven by an environment variable.

:author: Ronaldo Webb
:since: 1.0.0
"""

import importlib.resources
import importlib.resources.abc
import os
from collections.abc import Sequence
from pathlib import Path
from logenrich import setup_logger


class EnvDirBootstrap:
    """
    Bootstraps a directory from distribution package resources.

    The directory path is read from an environment variable.  On the first
    call to :meth:`setup` the directory is created and the provided resources
    are copied from the specified package.  Subsequent calls to :meth:`setup`
    are no-ops when the directory already exists.

    If the environment variable is not set, :meth:`resolve` falls back to
    locating the resource directly within the package.

    :author: Ronaldo Webb
    :since: 1.0.0
    """

    def __init__(self, env_var: str, resources: Sequence[str], package: str) -> None:
        """
        Initialise the bootstrapper.

        :param env_var: Name of the environment variable that holds the
            target directory path.
        :param resources: Names of files or directories within *package*
            to copy into the target directory on first bootstrap.
        :param package: Fully-qualified name of the package that contains
            the resources (e.g. ``"my_app.data"``).
        :author: Ronaldo Webb
        :since: 1.0.0
        """
        self._env_var = env_var
        self._resources = tuple(resources)
        self._package = package
        self._logger = setup_logger(__name__)

    def _get_env_dir(self) -> str | None:
        """
        Return the value of the environment variable, or *None* if unset.

        :return: Directory path string or ``None``.
        :author: Ronaldo Webb
        :since: 1.0.0
        """
        return os.environ.get(self._env_var)

    def _copy_traversable(
        self,
        source: importlib.resources.abc.Traversable,
        target: Path,
    ) -> None:
        """
        Recursively copy a *Traversable* directory tree into *target*.

        :param source: Source traversable directory.
        :param target: Destination directory path.
        :author: Ronaldo Webb
        :since: 1.0.0
        """
        for item in source.iterdir():
            dest = target / item.name
            if item.is_dir():
                dest.mkdir(parents=True, exist_ok=True)
                self._copy_traversable(item, dest)
            else:
                dest.write_bytes(item.read_bytes())

    def _copy_resource(self, resource: str, target_dir: Path) -> None:
        """
        Copy a single package resource into *target_dir*.

        If *resource* is a file it is copied directly.  If it is a directory
        it is copied recursively.

        :param resource: Relative resource name within the package.
        :param target_dir: Destination directory for the copied resource.
        :author: Ronaldo Webb
        :since: 1.0.0
        """
        ref = importlib.resources.files(self._package).joinpath(resource)
        dest = target_dir / resource
        if ref.is_file():
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(ref.read_bytes())
        elif ref.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
            self._copy_traversable(ref, dest)

    def get_dir(self) -> Path:
        """
        Return the bootstrap directory path.

        If the environment variable is set, returns its value as a resolved
        :class:`~pathlib.Path`.  Otherwise, returns the path of the package
        resource directory.

        :return: Absolute :class:`~pathlib.Path` to the bootstrap directory.
        :author: Ronaldo Webb
        :since: 1.1.0
        """
        env_dir = self._get_env_dir()
        if env_dir is not None:
            return Path(env_dir).resolve()
        return Path(str(importlib.resources.files(self._package)))

    def setup(self) -> None:
        """
        Bootstrap the environment directory.

        Creates the directory specified by the environment variable and
        copies any resources that are not already present in it.  If the
        environment variable is not set this method returns immediately
        without making any changes.  Resources that already exist in the
        target directory are left untouched.

        :author: Ronaldo Webb
        :since: 1.0.0
        """
        env_dir = self._get_env_dir()
        if env_dir is None:
            self._logger.debug(
                "Environment variable '%s' is not set; skipping setup.",
                self._env_var,
            )
            return
        target = self.get_dir()
        target.mkdir(parents=True, exist_ok=True)
        copied = 0
        for resource in self._resources:
            if (target / resource).exists():
                self._logger.debug(
                    "Resource '%s' already exists in '%s'; skipping.", resource, target
                )
                continue
            self._copy_resource(resource, target)
            copied += 1
        if copied > 0:
            self._logger.info(
                "Directory '%s' bootstrapped with %d resource(s).",
                target,
                copied,
            )

    def resolve(self, name: str) -> Path:
        """
        Return the full path to *name* under the bootstrap directory.

        If the environment variable is set, the path is constructed as
        ``<env_dir>/<name>`` and returned only when it exists on the
        file system.  If the environment variable is not set, the resource
        is looked up directly within the package and its path is returned.

        :param name: Relative file or directory name to resolve.
        :return: Absolute :class:`~pathlib.Path` to the resolved resource.
        :raises FileNotFoundError: When the path does not exist under the
            environment directory, or when the environment variable is unset
            and the resource cannot be found in the package.
        :author: Ronaldo Webb
        :since: 1.0.0

        .. note::
            When the environment variable is unset, the path is derived
            directly from the installed package resource tree.  The package
            must therefore be installed as an **unpacked directory** (the
            default for ``pip install`` and ``poetry install``).  Zip-archived
            wheels or zip-import environments are not supported by this
            fallback path.
        """
        env_dir = self._get_env_dir()
        base = (
            Path(env_dir).resolve()
            if env_dir is not None
            else Path(str(importlib.resources.files(self._package)))
        )
        path = base / name
        if env_dir is not None:
            if path.exists():
                return path
            raise FileNotFoundError(f"Path does not exist under '{env_dir}': {name}")
        ref = importlib.resources.files(self._package).joinpath(name)
        if ref.is_file() or ref.is_dir():
            return path
        raise FileNotFoundError(
            f"Resource '{name}' not found in package '{self._package}'."
        )
