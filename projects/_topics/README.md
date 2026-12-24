# Topic scout output

`tools/.venv/bin/pastiche topics` writes `<date>.md` (ranked table + starting angles) and `<date>.json` here.
Sources: ANI (official RSS; Google News mirror of ANI sections when aninews.in refuses automated clients) and
Hacker News (Algolia API, Firebase fallback). One subject instead of the day's news: `pastiche ani <words>`. What people are saying about it: `/research <topic>` → `research-<slug>.md`.
Audience weights from `episodes/audience.jsonl` tilt the ranking (shown as `audience ×N` in the why column). Scoring lives in `tools/pastiche/topics.py` (`BUCKETS`, `PENALTY`).
`covered.txt`: topics already made; add a line per shipped episode. Tests: `tools/tests/test_topics.py`.
