import importlib.util
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(
        name.replace("-", "_"), SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DogfoodTests(unittest.TestCase):
    def test_repo_passes_its_own_checkers(self):
        self.assertEqual(load("check-all").main([]), 0)


if __name__ == "__main__":
    unittest.main()
