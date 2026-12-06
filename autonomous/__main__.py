"""CLI entrypoint for `python -m autonomous`."""

import sys
from autonomous.orchestrator import main

if __name__ == "__main__":
    sys.exit(main())
