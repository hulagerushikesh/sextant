"""sextant: a knowledge base that is a real MCP server.

One top level for the whole project. Until 0.9.0 it was three -- `tools`,
`mcp_server` and `eval` -- which is fine inside a checkout and not fine in
anybody else's `site-packages`, where all three names are already taken by
other distributions on PyPI.
"""

import os
from importlib.metadata import PackageNotFoundError, version

# ONNX Runtime, which runs both search models, reports to Microsoft by default:
# the computer's model, chip, system, network type and a lasting device number.
# It reads this switch once, when it loads, so it is set before anything else in
# the package can import it. Set outright, not as a default: sextant says it
# uploads nothing. Chroma's own reporting does nothing in today's version; the
# second switch covers the older ones the install still accepts.
os.environ["ORT_DISABLE_TELEMETRY"] = "1"
os.environ["ANONYMIZED_TELEMETRY"] = "False"

try:
    __version__ = version("sextant-kb")
except PackageNotFoundError:
    # The Claude Desktop bundle carries this source without installing it, so
    # there is no package metadata; `bundle/build.py` writes the version in
    # beside it. 0.10.0's bundle told its host it was "0.0.0+unknown".
    try:
        from sextant._bundle_version import VERSION
    except ImportError:  # a source tree with nothing installed
        VERSION = "0.0.0+unknown"
    __version__ = VERSION

__all__ = ["__version__"]
