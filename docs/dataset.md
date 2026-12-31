# Test dataset

Rebuild (from `datasets/`):

    ../backend/.venv/bin/python scripts/build_incidents.py

- 6 dev and 6 held-out synthetic bugs in `sample_shop`.
- Never tune against the held-out set.
- Limitations: one small app, hand-written bugs, and both sets share the
  same code. Results will not show how well DebugMind works on real projects.
