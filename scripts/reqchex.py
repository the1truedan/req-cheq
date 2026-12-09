#!/usr/bin/env python3
"""Pre-0.8.0 name, kept so hooks wired to scripts/reqchex.py keep working. Runs scripts/reqcheq.py."""
import os, runpy, sys
sys.argv[0] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqcheq.py")
runpy.run_path(sys.argv[0], run_name="__main__")
