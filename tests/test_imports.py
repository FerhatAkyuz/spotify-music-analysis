"""Tüm modüllerin desteklenen her Python sürümünde içe aktarılabildiğini doğrular."""
import importlib

import pytest

MODULES = ["config", "data_loader", "cleaning", "analysis", "model", "clustering",
           "recommender", "visualization", "interactive", "report"]


@pytest.mark.parametrize("name", MODULES)
def test_module_imports(name):
    importlib.import_module(f"src.{name}")


def test_cli_parser_builds():
    import main
    parser = main.build_parser()
    args = parser.parse_args(["recommend", "Blinding Lights", "-n", "3"])
    assert args.title == "Blinding Lights" and args.n == 3
