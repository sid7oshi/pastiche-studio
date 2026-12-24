# Briefing a project

**Step 0, series episodes (KNOCK-ON and future shows): pick the topic from the scout, not from memory.**
Run `tools/.venv/bin/pastiche topics` (ANI via RSS + Hacker News API → `projects/_topics/<date>.md`, ranked on
the KNOCK-ON formula: money · everyday life · cause→effect · surprise · India; hard news penalised; covered topics
removed). Offer Gato the top 3 with one-line angles; he picks. After the episode ships, add a line of its key words
to `projects/_topics/covered.txt` so the scout never suggests it again. The scout finds topics; it never supplies facts:
every claim still needs primary sources in `description.md`. Once episodes are logged with `pastiche audience`, the ranking leans towards
what our own audience rewarded. For the topic he picks, `/research <topic>` finds the two camps before the script is written.

Create `projects/<slug>/brief.md` from this template. Media stays in `media/` (gitignored). The project folder
holds only text: brief, EDL, notes, approvals.

```md
# <Title>
**Deliverables:** <platform · aspect · length · fps · due> + `description.md` (YT Shorts description + IG caption with numbered sources and credits)
**Audience / one-line idea:** <who, and the single thing they should feel or know>

## Pastiche formula
<Source A>'s <job: pacing/grade/type/sound> × <Source B>'s <job> × <Source C>'s <job> × our signature (<which signature rule>)

## Targets (from style/genome.json, then adjusted)
| metric | target | from |
|---|---|---|
| ASL | 1.4 s | lifestyle genome (1.2), slowed for story |
| cuts/min | ... | |
| look tags | milky blacks, warm mids, 35 mm grain | gawx-cinema.md |
| loudness | -14 LUFS (YouTube/IG) | |
| cuts on hits | ≥ 2x chance | doctrine §5 |

## Structure
Hook (0–3 s) → ... → button. Beat sheet with timecodes.

## Shot list / asset list
| # | shot | source (footage / AE / Blender / stock) | hero device | sound |

## Risks & licences
```

Rules: three sources at most. Each target cites where it came from. If no reference in the genome fits,
run `/study` on two or three references first. Don't guess.
