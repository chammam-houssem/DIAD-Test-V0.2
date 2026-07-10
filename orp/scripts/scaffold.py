#!/usr/bin/env python3

from pathlib import Path
import sys

repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root))

from scaffold import main

if __name__ == "__main__":
    main()
