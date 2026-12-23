"""The package's old name. `import edgewise.x` gives the module `lemma.x`, the same object, never a second copy.

Two things still use the old name: a desktop app installed before 2026-12-23 starts `edgewise.api.app` and copies updates over
its old files, and past research rounds stay as they were run (some record each other's checksum). New code imports `lemma`.
"""
import importlib
import importlib.abc
import importlib.machinery
import sys


class _OldName(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, path=None, target=None):
        return importlib.machinery.ModuleSpec(name, self) if name.startswith("edgewise.") else None

    def create_module(self, spec):
        module = importlib.import_module("lemma" + spec.name.removeprefix("edgewise"))
        spec.loader_state = module.__spec__  # the import system overwrites it with the old name; exec_module puts it back
        return module

    def exec_module(self, module):
        module.__spec__ = module.__spec__.loader_state


sys.meta_path.insert(0, _OldName())
