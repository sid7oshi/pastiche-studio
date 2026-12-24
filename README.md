# PASTICHE STUDIO

*A taste-based video editor built on Claude Code. It learns one editor's taste from references and verdicts, learns the audience from
results, and runs the YouTube + Instagram side of a faceless media house up to the moment of posting.*
`v0.2 · started 2026-12-06`

> We don't hide our references. We name them, take them apart, and put them back together in a new order.
> The remix is the signature. (`style/ART-DIRECTION.md`)

## Use cases
| # | you want to… | say | you get |
|---|---|---|---|
| 1 | **Find today's episode** | `pastiche topics` | ANI (India) + Hacker News stories, scored on money · everyday life · cause→effect · surprise · India, minus what you've already covered |
| 2 | **Check the Indian angle on a subject** | `pastiche ani onion prices` | ANI's own headlines on it, newest first, with links |
| 3 | **Know what people are arguing about** | `/research RAM prices` | a one-page brief from the last 30 days: the two camps, real quotes with links, what's unproven, three angles |
| 4 | **Write a faceless short** | `/yt script …` or `/ig reel …` | several scored hooks, a spoken script in your voice (`style/VOICE.md`), a timed beat sheet, what's on screen for every beat |
| 5 | **Steal like an artist** | `/study <url>` | a reference measured (pacing, cuts, grade, palette, loudness, beat alignment) and folded into the stylebook |
| 6 | **Make the video** | `/brief` → `/cut` `/motion` `/grade` `/sfx` `/blender` | an edit built in Premiere, After Effects and Blender (or Remotion for KNOCK-ON) against numeric targets from your own taste |
| 7 | **Get an honest second opinion** | `/critique <render>` | APPROVE / RECUT / RETHINK with timecoded fixes. Your notes become rules |
| 8 | **Package it for YouTube** | `/yt package <episode>` | title options linted against the thumbnail words, thumbnail brief, description with numbered sources, pinned comment |
| 9 | **Package it for Instagram** | `/ig package <episode>` | a caption checked against the "… more" cut, 5 hashtags at most, sources and credits kept |
| 10 | **Get more out of one video** | `/yt shorts`, `/ig carousel`, `/ig story` | Shorts, a carousel and a story sequence from the same material |
| 11 | **Handle the comments** | `/yt comments`, `/ig replies` + paste them | comments sorted by what deserves an answer, replies in your voice, the one to pin, ideas for the next episode |
| 12 | **Find out why people left** | `/learn ep03 retention.csv` | the second they left and the line being spoken at that moment |
| 13 | **Learn from a post** | `/learn ep03 <youtube url>` | the result as a multiple of *your own* median. With enough episodes it re-weights the topic scout |
| 14 | **Study the niche** | `/yt viral`, `/ig viral` | other channels' outliers, ranked by how far each beat its own channel, and the hook formula each one used |
| 15 | **Plan the week or audit the channel** | `/yt plan`, `/ig plan`, `/yt audit` | a plan sized to your real hours; an audit that ends in one fix |

**A week of KNOCK-ON, end to end:** `pastiche topics` → pick one → `/research` → `/brief` → `/yt script` → build and mix → `/critique` →
`/yt package` + `/ig package` → **you post** → `/learn` → `/wrap`.

### What it doesn't do
- **It never posts, comments, DMs or logs in.** It hands you a block to paste, and you decide.
- **It can't see your private analytics.** Public YouTube numbers come from the link; Instagram numbers, retention and shares come from you.
- **ANI has no public API.** We read its RSS, and when aninews.in refuses scripts (it does today) we use Google News' index of ANI.
- **Hook scores aren't predictions.** They're a reason to look again. Taste gets the last word.
- **Headlines and comments are leads, not facts.** Every on-screen claim still needs a primary source in the description.

## Commands
| command | what it does |
|---|---|
| `/study` `/brief` `/critique` | learn a reference · start a project with a pastiche formula and targets · judge a cut |
| `/cut` `/motion` `/grade` `/sfx` `/blender` | build it: Premiere, After Effects, colour, sound with a licence check, 3D/VFX |
| `/research` `/yt` `/ig` | what people are saying · the YouTube desk · the Instagram desk |
| `/learn` `/wrap` | results and verdicts → taste · update state, diary and learnings, then commit |
| `pastiche topics · ani · audience · study · genome · sfx · doctor` | the CLI underneath (`tools/`, tested Python) |

## Where this is going: a media house, one step at a time
Pastiche started as one editor's assistant. The plan is a small media house: series with their own formats, a repeatable pipeline from
topic to published cut, and a taste that is measurably Gato's. Each step only ships once the one before it works.

| step | what | status |
|---|---|---|
| 1 | **Taste engine**: study references, distil the stylebook, measure every cut against it | working (`/study`, `pastiche genome`) |
| 2 | **A series as a lab**: KNOCK-ON, 45–50 s explainers that follow one weird chain of cause and effect | EP01–EP03 built |
| 3 | **Automated topic selection**: ANI + Hacker News scout, scored against the series' angles, de-duplicated against covered topics | working (`pastiche topics`) |
| 4 | **Production QA as code**: sources-in-description, licence registry, measured mix (`check_mix.py`), loudness/colour-tagged masters | working |
| 5 | **YouTube + Instagram desks**: scripts, packaging, captions, replies, plans and audits in house voice | working (`/yt`, `/ig`), new in v0.2 |
| 6 | **Audience loop**: each episode's results feed the topic scorer | built (`/learn`); needs 4+ published posts per platform before it moves anything |
| 7 | More formats and voices on the same pipeline; paid licences (voice, music) before anything is monetised | later |

### KNOCK-ON: the experiment
KNOCK-ON is Gato's experiment in **knowing an audience, learning editing, and sharpening taste** in public-facing work. Each episode is a
45–50 s chain ("X caused Y"), every on-screen number maps to a numbered source in the description, the verdict is labelled as ours,
and the ending asks a question instead of asking for a like. What we learn per episode (pace, mix, what people argue about) goes back
into `memory/feedback.md` and the stylebook. Code: `Knock On/` (Remotion). Episodes: `episodes/to-publish/`.

## How it learns
```
references ──/study──▶ style/references/*  ──genome──▶ style/STYLEBOOK.md ◀── memory/feedback.md ◀── your verdicts
published posts ──/learn──▶ episodes/audience.jsonl ──× own median──▶ topic scout weights (×0.75 to ×1.5)
```
**Taste loop.** Numbers come from `tools/` (tested Python). Taste comes from eye notes and feedback. A note that shows up three times
becomes a stylebook rule.
**Audience loop.** A post is judged against the channel's own median, never by raw views. Nothing moves until a platform has 4 posts and
a theme has 3 episodes, and the effect is capped. When the numbers disagree with your taste, it shows you and you decide. The stylebook is capped at 260 lines,
so the editor's whole taste loads in one cheap read.

## Why sessions stay cheap
- `CLAUDE.md` (≤80 lines) + `memory/STATE.md` (≤60) are the only always-loaded files. `pastiche budget` enforces the caps.
- Indexes instead of folder walks: `style/INDEX.md`, `style/genome.json`, `.claude/skills/pastiche/references/vendor-index.md`.
- 63 third-party skill files sit in `vendor/` as pinned submodules. They're **not** auto-loaded, and the router opens one when a task needs it.
- Irrelevant global plugins are disabled for this project (`.claude/settings.json`). Media is deny-listed from reads.
- Visual review happens on one contact sheet, not dozens of frames. Mechanical jobs go to a `sonnet` subagent (`render-runner`).
- `/wrap` leaves a 60-line STATE so the next session starts warm without re-scanning anything.

## Layout
```
CLAUDE.md                 boot file (always loaded)
.claude/skills/pastiche   the editor: persona, rules, mode playbooks, vendor router
.claude/commands          /study /brief /cut /motion /grade /sfx /blender /critique /research /yt /ig /learn /wrap
.claude/agents            render-runner (sonnet, mechanical), critic (opus, second opinion)
style/                    ART-DIRECTION, STYLEBOOK, VOICE, INDEX, genome.json, references/<slug>/
memory/                   STATE, LEARNINGS (tool gotchas), feedback (verdicts), diary/ (build log)
projects/<p>/             brief, EDL, beats, approvals (text only)
tools/                    `pastiche` CLI (Python 3.12, uv) + pytest suite
episodes/                 to-publish/, audience.jsonl + AUDIENCE.md (created by the first /learn)
scripts/                  setup.sh, link_skills.sh, research.sh (last30days, locked down), pr.mjs (Premiere bridge), pr_build.mjs (EDL → verified timeline)
assets/                   REGISTRY.md (licences), luts/, presets/, sfx/catalog.tsv
vendor/                   pinned submodules: Premiere MCP, ghost-editor, claude-shorts, iart motion packs, threejs-skills,
                          last30days, youtube-agent-skill, instagram-agent-skill
media/                    GITIGNORED: refs, raw, renders, derived
```

## Setup (new Mac)
```bash
git clone --recurse-submodules --shallow-submodules https://github.com/sid7oshi/pastiche-studio.git
cd pastiche-studio && bash scripts/setup.sh
```
Then once: AE > Settings > Scripting & Expressions > *Allow Scripts to Write Files and Access Network*; Premiere >
Window > Extensions > *MCP Bridge (CEP)*; open Blender. Check everything with `pastiche doctor`.

Already cloned it before v0.2? `git pull && git submodule update --init --depth 1 && bash scripts/link_skills.sh`.

**Use the skills from any folder.** `scripts/link_skills.sh` (setup runs it) links all 25 `yt-*`, `ig-*` and `last30days` skills into
`~/.claude/skills`, so `/yt-script`, `/ig-caption` or `/last30days` work in every Claude Code session, in your voice. Inside this repo,
prefer `/yt`, `/ig` and `/research`: they add the house rules and the locked-down research settings.

## The three social packs
Pinned as submodules, unmodified, MIT licensed. Our rules sit on top in `.claude/skills/pastiche/references/social.md`.

| pack | by | what we use it for |
|---|---|---|
| [last30days-skill](https://github.com/mvanhorn/last30days-skill) | Matt Van Horn | what people said about a topic this month |
| [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) | Jake Schincariol | 11 YouTube skills: script, package, retention, Shorts, comments, plan, audit… |
| [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) | Jake Schincariol | 13 Instagram skills: reel, caption, carousel, story, replies, plan, audit… |

last30days can read browser cookies, check the Keychain, download a native binary and publish reports. `scripts/research.sh` turns all of
that off. YouTube and Hacker News work with no keys; Reddit usually blocks keyless access. For more sources, add your own keys to
`~/.config/last30days/.env`.

## Considered and not used
- **MotionClone**: Windows-only launcher and uses a ChatGPT/Codex login. Its idea ("rebuild the reference, compare side by side")
  lives on here as `/study` → `/critique` on our own renders.
- **awesome-claude-video-skills**: a catalogue, not a tool. Our picks from it are the vendor submodules.
- **WhisperX** (v1): replaced by mlx-whisper, which runs natively on Apple silicon.
