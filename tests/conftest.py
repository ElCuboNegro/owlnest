import pytest


def pytest_addoption(parser):
    parser.addoption(
        "--run-manual",
        action="store_true",
        default=False,
        help="Run manual/physical tests that require human confirmation",
    )


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "manual: mark test as requiring manual confirmation"
    )


def pytest_collection_modifyitems(config, items):
    if config.getoption("--run-manual"):
        return
    skip_manual = pytest.mark.skip(reason="need --run-manual option to run")
    for item in items:
        if "manual" in item.keywords:
            item.add_marker(skip_manual)


"""
Dummy conftest.py for owlnest.

If you don't know what this is for, just leave it empty.
Read more about conftest.py under:
- https://docs.pytest.org/en/stable/fixture.html
- https://docs.pytest.org/en/stable/writing_plugins.html
"""

# import pytest
