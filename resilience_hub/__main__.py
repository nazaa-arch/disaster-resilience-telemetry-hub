"""Module entry point for `python -m resilience_hub`."""

import sys

from resilience_hub.cli import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
