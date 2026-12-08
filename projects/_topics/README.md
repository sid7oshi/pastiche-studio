# Topic scout output

`tools/.venv/bin/pastiche topics` writes `<date>.md` (ranked table + starting angles) and `<date>.json` here.
Sources: ANI (official RSS; Google News mirror of ANI sections when aninews.in refuses automated clients) and
Hacker News (Algolia API, Firebase fallback). Scoring lives in `tools/pastiche/topics.py` (`BUCKETS`, `PENALTY`).
`covered.txt`: topics already made; add a line per shipped episode. Tests: `tools/tests/test_topics.py`.
