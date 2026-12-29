"""JuniperCascor Client - Python client library for the JuniperCascor REST/WebSocket API.

This package provides HTTP and WebSocket clients for interacting with the
JuniperCascor cascade correlation neural network training service.
"""

import logging

from juniper_cascor_client.client import JuniperCascorClient
from juniper_cascor_client.exceptions import JuniperCascorClientError, JuniperCascorConfigurationError, JuniperCascorConflictError, JuniperCascorConnectionError, JuniperCascorNotFoundError, JuniperCascorOverloadError, JuniperCascorServiceUnavailableError, JuniperCascorTimeoutError, JuniperCascorValidationError
from juniper_cascor_client.ws_client import CascorControlStream, CascorTrainingStream

# LR-85 (juniper-ml notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md): a library configures no handler
# and writes no file. The NullHandler on the package's top-level logger keeps a host that configures no logging from
# getting this package's WARNING and ERROR records on stderr through logging's last-resort handler. A host that does
# configure logging gets every record, at the level it sets.
logging.getLogger(__name__).addHandler(logging.NullHandler())

# Kept in lockstep with [project].version in pyproject.toml (CL1 also fixed a
# pre-existing drift where this constant had been left at 0.4.0 while the
# package shipped 0.5.x/0.6.x).
__version__ = "0.8.0"

__all__ = [
    "JuniperCascorClient",
    "CascorTrainingStream",
    "CascorControlStream",
    "JuniperCascorClientError",
    "JuniperCascorConfigurationError",
    "JuniperCascorConflictError",
    "JuniperCascorConnectionError",
    "JuniperCascorNotFoundError",
    "JuniperCascorOverloadError",
    "JuniperCascorServiceUnavailableError",
    "JuniperCascorTimeoutError",
    "JuniperCascorValidationError",
    "__version__",
]
