"""Feed the normal CLI a one-card, synthetic deck for the VHS recording."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import project


if __name__ == "__main__":
    project.vocab = [{"english": "tree", "german": "Baum"}]
    raise SystemExit(project.main())
