# PASTICHE STUDIO

*A media house in the making: an editor, colourist and motion director built on Claude Code that learns one editor's taste,
then scouts, writes, cuts, mixes and packages the work.*
`private · v0.1 · started 2026-12-06`

> We don't hide our references. We name them, take them apart, and put them back together in a new order.
> The remix is the signature. (`style/ART-DIRECTION.md`)

## What it does
| you say | it does |
|---|---|
| `/study <youtube-url or file>` | downloads (yt-dlp), measures pacing / cuts / grade / palette / motion / loudness / beat- and speech-alignment, builds a contact sheet, writes eye notes, and updates the stylebook |
| `/brief <idea>` | writes a project brief with a **pastiche formula** (A's pacing × B's grade × C's type) and numeric targets from the genome |
| `/cut <project>` | plans an EDL and builds it in **Premiere Pro** through MCP, verified frame-exact, then measures the render against the targets |
| `/motion <beat>` | Vox-grammar explainer motion in **After Effects** through MCP (maps, documents, collage, kinetic type) |
| `/grade`, `/sfx`, `/blender` | measured colour, sound design with a licence check, 3D/VFX in **Blender** through MCP |
| `/critique <render>` | an APPROVE / RECUT / RETHINK verdict and fixes with timecodes. Gato's notes become rules |
| `pastiche topics` | scouts ANI (India) + Hacker News, scores stories against the series' angles, skips what we already covered, writes `projects/_topics/<date>.md` |
| `/wrap` | updates state, diary and learnings, then commits and pushes |

## Where this is going: a media house, one step at a time
Pastiche started as one editor's assistant. The plan is a small media house: series with their own formats, a repeatable pipeline from
topic to published cut, and a taste that is measurably Gato's. Each step only ships once the one before it works.

| step | what | status |
|---|---|---|
| 1 | **Taste engine**: study references, distil the stylebook, measure every cut against it | working (`/study`, `pastiche genome`) |
| 2 | **A series as a lab**: KNOCK-ON, 45–50 s explainers that follow one weird chain of cause and effect | EP01–EP03 built |
| 3 | **Automated topic selection**: ANI + Hacker News scout, scored against the series' angles, de-duplicated against covered topics | working (`pastiche topics`) |
| 4 | **Production QA as code**: sources-in-description, licence registry, measured mix (`check_mix.py`), loudness/colour-tagged masters | working |
| 5 | Audience loop: read each episode's numbers + comments back into the stylebook and the topic scorer | next |
| 6 | More formats and voices on the same pipeline; paid licences (voice, music) before anything is monetised | later |

### KNOCK-ON: the experiment
KNOCK-ON is Gato's experiment in **knowing an audience, learning editing, and sharpening taste** in public-facing work. Each episode is a
45–50 s chain ("X caused Y"), every on-screen number maps to a numbered source in the description, the verdict is labelled as ours,
and the ending asks a question instead of asking for a like. What we learn per episode (pace, mix, what people argue about) goes back
into `memory/feedback.md` and the stylebook. Code: `Knock On/` (Remotion). Episodes: `episodes/to-publish/`.

## How it learns
```
references ──/study──▶ style/references/*  ──genome──▶ style/STYLEBOOK.md ◀── memory/feedback.md ◀── your verdicts
```
Numbers come from `tools/` (tested Python). Taste comes from eye notes and feedback. The stylebook is capped at 260 lines,
so the editor's whole taste loads in one cheap read.

## Why sessions stay cheap
- `CLAUDE.md` (≤80 lines) + `memory/STATE.md` (≤60) are the only always-loaded files. `pastiche budget` enforces the caps.
- Indexes instead of folder walks: `style/INDEX.md`, `style/genome.json`, `.claude/skills/pastiche/references/vendor-index.md`.
- 37 third-party skills sit in `vendor/` as pinned submodules. They're **not** auto-loaded, and the router opens one when a task needs it.
- Irrelevant global plugins are disabled for this project (`.claude/settings.json`). Media is deny-listed from reads.
- Visual review happens on one contact sheet, not dozens of frames. Mechanical jobs go to a `sonnet` subagent (`render-runner`).
- `/wrap` leaves a 60-line STATE so the next session starts warm without re-scanning anything.

## Layout
```
CLAUDE.md                 boot file (always loaded)
.claude/skills/pastiche   the editor: persona, rules, mode playbooks, vendor router
.claude/commands          /study /brief /cut /motion /grade /sfx /blender /critique /wrap
.claude/agents            render-runner (sonnet, mechanical), critic (opus, second opinion)
style/                    ART-DIRECTION, STYLEBOOK, INDEX, genome.json, references/<slug>/
memory/                   STATE, LEARNINGS (tool gotchas), feedback (verdicts), diary/ (build log)
projects/<p>/             brief, EDL, beats, approvals (text only)
tools/                    `pastiche` CLI (Python 3.12, uv) + pytest suite
scripts/                  setup.sh, pr.mjs (Premiere bridge), pr_build.mjs (EDL → verified timeline)
assets/                   REGISTRY.md (licences), luts/, presets/, sfx/catalog.tsv
vendor/                   pinned submodules: Premiere MCP, ghost-editor, claude-shorts, iart motion packs, threejs-skills
media/                    GITIGNORED: refs, raw, renders, derived
```

## Setup (new Mac)
```bash
git clone --recurse-submodules --shallow-submodules https://github.com/Sidneiex/pastiche-studio.git
cd pastiche-studio && bash scripts/setup.sh
```
Then once: AE > Settings > Scripting & Expressions > *Allow Scripts to Write Files and Access Network*; Premiere >
Window > Extensions > *MCP Bridge (CEP)*; open Blender. Check everything with `pastiche doctor`.

## Considered and not used
- **MotionClone**: Windows-only launcher and uses a ChatGPT/Codex login. Its idea ("rebuild the reference, compare side by side")
  lives on here as `/study` → `/critique` on our own renders.
- **awesome-claude-video-skills**: a catalogue, not a tool. Our picks from it are the vendor submodules.
- **WhisperX** (v1): replaced by mlx-whisper, which runs natively on Apple silicon.
