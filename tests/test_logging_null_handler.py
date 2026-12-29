#####################################################################################################################################################################################################
# Project:       Juniper
# Sub-Project:   juniper-cascor-client
# Application:   juniper_cascor_client
# File Name:     test_logging_null_handler.py
# Author:        Paul Calnon
# Version:       0.8.0
#
# Date Created:  2026-12-29
# Last Modified: 2026-12-29
#
# License:       MIT License
# Copyright:     Copyright (c) 2024-2026 Paul Calnon
#
# Description:
#    Importing the package adds one NullHandler to its top-level logger and
#    configures no other handler, level or file (juniper-ml logging
#    requirement LR-85).
#####################################################################################################################################################################################################

"""LR-85: importing ``juniper_cascor_client`` adds one ``NullHandler`` and configures nothing else.

A library must leave logging to its host: no handler that writes anywhere, no file, no level, no ``propagate = False``.
The probe runs in a fresh interpreter, so no handler pytest or another test installed can make it pass or fail.
"""

import json
import subprocess  # nosec B404 - runs this interpreter on a fixed probe
import sys

import pytest

_PROBE = """
import json
import logging

import juniper_cascor_client

package_loggers = {name: logger for name, logger in logging.Logger.manager.loggerDict.items() if isinstance(logger, logging.Logger) and (name == "juniper_cascor_client" or name.startswith("juniper_cascor_client."))}
print(
    json.dumps(
        {
            "file": juniper_cascor_client.__file__,
            "top": [type(handler).__name__ for handler in logging.getLogger("juniper_cascor_client").handlers],
            "root": [type(handler).__name__ for handler in logging.getLogger().handlers],
            "children_with_handlers": sorted(name for name, logger in package_loggers.items() if name != "juniper_cascor_client" and logger.handlers),
            "non_propagating": sorted(name for name, logger in package_loggers.items() if not logger.propagate),
            "with_own_level": sorted(name for name, logger in package_loggers.items() if logger.level != logging.NOTSET),
            "children": sorted(name for name in package_loggers if name != "juniper_cascor_client"),
        }
    )
)
"""


@pytest.mark.unit
def test_import_adds_one_null_handler_and_configures_nothing_else():
    completed = subprocess.run([sys.executable, "-c", _PROBE], capture_output=True, text=True, check=True)  # nosec B603 - fixed argv: this interpreter and the probe above
    probe = json.loads(completed.stdout)

    assert probe["top"] == ["NullHandler"], probe
    assert probe["root"] == [], probe
    # Anti-vacuous guard: the package's module loggers exist, so the three checks below have something to look at.
    assert probe["children"], probe
    assert probe["children_with_handlers"] == [], probe
    assert probe["non_propagating"] == [], probe
    assert probe["with_own_level"] == [], probe
