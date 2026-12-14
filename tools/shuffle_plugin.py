"""pytest plugin: run tests in a reproducible shuffled order.

Usage (PowerShell):  $env:SHUFFLE_SEED = "3"; python -m pytest -p tools.shuffle_plugin
Without SHUFFLE_SEED the plugin does nothing.
"""
import os
import random


def _seed():
    value = os.environ.get("SHUFFLE_SEED")
    return int(value) if value not in (None, "") else None


def pytest_report_header(config):
    seed = _seed()
    return f"shuffle seed: {seed}" if seed is not None else "shuffle: off"


def pytest_collection_modifyitems(session, config, items):
    seed = _seed()
    if seed is not None:
        random.Random(seed).shuffle(items)


def pytest_collection_finish(session):
    if _seed() is not None:
        reporter = session.config.pluginmanager.get_plugin("terminalreporter")
        if reporter is not None:
            reporter.write_line("execution order: " + " -> ".join(i.name for i in session.items))
