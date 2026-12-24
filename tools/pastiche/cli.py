"""pastiche — command line for the Pastiche Studio editor.

  pastiche study <url|file> [--slug S] [--genre G] [--speech auto|off]   analyse a reference into style/references/
  pastiche fetch <url> [--genre G]                                       download only
  pastiche cuts <file>                                                   print cut list + pacing
  pastiche look <file>                                                   grade fingerprint + palette
  pastiche genome                                                        rebuild style/INDEX.md, genome.json, STYLEBOOK numbers
  pastiche vendor-index                                                  rebuild the third-party skill router
  pastiche sfx-index [folders...]                                        catalogue local SFX into assets/sfx/catalog.tsv
  pastiche sfx <words...> [--commercial]                                 search the SFX catalogue (licence-aware)
  pastiche clone <url|file> [--slug S] [--brief "..."] [--author gemini|manual]   rebuild a motion piece as an editable spec
  pastiche clone-render <slug> [--variant house] [--no-render]           re-render + re-score after editing spec.json
  pastiche clone-remix <slug>                                            the clone in the house look (spec.house.json ...)
  pastiche copylook make <ref|slug> --name N [--describe]                capture a look (LUT + look.json) into style/looks/
  pastiche copylook apply <look> <clip> <out> [--strength 0.8]           grade a clip into a look, then measure the result
  pastiche copylook split <look> <clip> <out.jpg> [--at s] | list        before/after still · list looks
  pastiche editlog <slug>                                                Gemini edit log of a studied reference
  pastiche gemini                                                        key + model check (never prints the key)
  pastiche sfx-fetch                                                     fetch the free Mixkit kit into media/sfx/mixkit
  pastiche topics [--limit 15] [--out DIR] [--json]                       topic scout: ANI RSS + Hacker News -> projects/_topics/<date>.md
  pastiche ani <words...> [--days 30] [--limit 20]                       search ANI's own headlines on a subject
  pastiche audience log <slug> --platform yt|ig [--url U] [--views N]    record how a published post did (YouTube URL fills itself in)
  pastiche audience report                                               rank posts vs our own median -> episodes/AUDIENCE.md
  pastiche diary "<title>" ["<body>"]                                    append to memory/diary/<today>.md
  pastiche budget                                                        check the always-read files stay small
  pastiche doctor                                                        toolchain + MCP health
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import paths


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="pastiche", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("study")
    s.add_argument("src")
    s.add_argument("--slug")
    s.add_argument("--genre", default="other", choices=paths.GENRES)
    s.add_argument("--speech", default="auto", choices=["auto", "off"])
    s.add_argument("--threshold", type=float, default=12.0, help="scdet scene threshold 0-100 (lower = more cuts)")
    s.add_argument("--notes")
    s.add_argument("--capture", default="clean", choices=["clean", "screen", "phone"],
                   help="how the reference was captured; non-clean audio is kept out of the genome")
    s.add_argument("--max-height", type=int, default=1080, help="download resolution cap for URLs (720 is plenty for analysis)")
    s.add_argument("--crop", help="W:H:X:Y: analyse only this region (screen recordings, phone-filmed screens)")

    f = sub.add_parser("fetch")
    f.add_argument("url")
    f.add_argument("--genre", default="other", choices=paths.GENRES)

    c = sub.add_parser("cuts")
    c.add_argument("file")
    c.add_argument("--threshold", type=float, default=12.0)

    lk = sub.add_parser("look")
    lk.add_argument("file")

    sub.add_parser("genome")
    sub.add_parser("vendor-index")
    si = sub.add_parser("sfx-index")
    si.add_argument("folders", nargs="*", help="default: ~/Desktop/SFX, media/sfx/mixkit, the CC0 pack, assets/sfx")
    sq = sub.add_parser("sfx")
    sq.add_argument("words", nargs="+")
    sq.add_argument("--commercial", action="store_true", help="only CC0 / commercial-OK sounds")
    sf = sub.add_parser("sfx-fetch")
    sf.add_argument("--only", help="comma-separated kit ids")
    sf.add_argument("--force", action="store_true")

    cl = sub.add_parser("clone")
    cl.add_argument("src")
    cl.add_argument("--slug")
    cl.add_argument("--brief", default="", help="a note for the rebuild, e.g. 'ignore the logo bug top-right'")
    cl.add_argument("--author", default="gemini", choices=["gemini", "manual"])
    cl.add_argument("--scene-seconds", type=float, default=6.0)
    cl.add_argument("--revise", type=int, default=2, help="revision rounds for the worst scenes (0 = off)")
    cl.add_argument("--workers", type=int, default=2)
    cl.add_argument("--model", help="Gemini model id (default: newest pro the key can use)")
    cl.add_argument("--no-render", action="store_true")
    cl.add_argument("--render-width", type=int)
    cr = sub.add_parser("clone-render")
    cr.add_argument("slug")
    cr.add_argument("--variant", default="", help="'' (the clone) or 'house'")
    cr.add_argument("--no-render", action="store_true")
    cr.add_argument("--render-width", type=int)
    cm = sub.add_parser("clone-remix")
    cm.add_argument("slug")
    cm.add_argument("--no-render", action="store_true")
    cm.add_argument("--render-width", type=int)

    lk2 = sub.add_parser("copylook")
    lsub = lk2.add_subparsers(dest="action", required=True)
    lm = lsub.add_parser("make")
    lm.add_argument("src", help="a file or a studied reference slug")
    lm.add_argument("--name", required=True)
    lm.add_argument("--frames", type=int, default=32)
    lm.add_argument("--describe", action="store_true", help="add a Gemini colourist write-up (look.md)")
    la = lsub.add_parser("apply")
    la.add_argument("look")
    la.add_argument("clip")
    la.add_argument("out")
    la.add_argument("--strength", type=float, default=1.0)
    la.add_argument("--generic", action="store_true", help="use the generic LUT instead of measuring the clip")
    la.add_argument("--grain", type=float, help="override grain (0 = none)")
    la.add_argument("--no-vignette", action="store_true")
    ls_ = lsub.add_parser("split")
    ls_.add_argument("look")
    ls_.add_argument("clip")
    ls_.add_argument("out")
    ls_.add_argument("--at", type=float)
    ls_.add_argument("--strength", type=float, default=1.0)
    lsub.add_parser("list")

    el = sub.add_parser("editlog")
    el.add_argument("slug")
    el.add_argument("--model")
    sub.add_parser("gemini")
    tp = sub.add_parser("topics")
    tp.add_argument("--limit", type=int, default=15)
    tp.add_argument("--out", help="output folder (default projects/_topics)")
    tp.add_argument("--json", action="store_true", help="print the ranked list as JSON instead of a table")
    an = sub.add_parser("ani")
    an.add_argument("words", nargs="+")
    an.add_argument("--days", type=int, default=30)
    an.add_argument("--limit", type=int, default=20)
    au = sub.add_parser("audience")
    asub = au.add_subparsers(dest="audience_cmd", required=True)
    al = asub.add_parser("log")
    al.add_argument("slug")
    al.add_argument("--platform", choices=["yt", "ig"], required=True)
    al.add_argument("--url", default="")
    al.add_argument("--title", default="")
    al.add_argument("--hook", default="", help="the first spoken line")
    al.add_argument("--theme", default="", help="what the comments argued about")
    al.add_argument("--date", help="date of the reading (default today)")
    for m in ("views", "likes", "comments", "shares", "saves", "follows"):
        al.add_argument(f"--{m}", type=int)
    al.add_argument("--hold3", type=float, help="%% still watching at 3 s")
    al.add_argument("--watched", type=float, help="average %% watched")
    asub.add_parser("report")
    d = sub.add_parser("diary")
    d.add_argument("title")
    d.add_argument("body", nargs="?", default="")
    sub.add_parser("budget")
    sub.add_parser("doctor")

    a = ap.parse_args(argv)

    if a.cmd == "study":
        from .study import study
        study(a.src, a.slug, a.genre, a.speech, a.threshold, notes=a.notes, crop=a.crop, capture=a.capture, max_height=a.max_height)
    elif a.cmd == "fetch":
        from .fetch import fetch
        p, meta = fetch(a.url, a.genre)
        print(json.dumps(meta, indent=1))
    elif a.cmd == "cuts":
        from .cuts import detect_cuts, pacing_stats
        from .media import probe
        cuts = detect_cuts(a.file, a.threshold)
        print(json.dumps({"cuts": cuts, "pacing": pacing_stats([x["t"] for x in cuts], probe(a.file).duration)}, indent=1))
    elif a.cmd == "look":
        from .color import grade_fingerprint, kmeans_palette
        from .cuts import detect_cuts, shots_from_cuts
        from .media import frames_at, probe
        p = probe(a.file)
        shots = shots_from_cuts([x["t"] for x in detect_cuts(a.file)], p.duration)[:48]
        fr = frames_at(a.file, [(x + y) / 2 for x, y in shots], 240)
        print(json.dumps({"grade": grade_fingerprint(fr), "palette": kmeans_palette(fr)}, indent=1))
    elif a.cmd == "genome":
        from .index import rebuild_index
        rebuild_index()
        print("rebuilt style/INDEX.md, style/genome.json, STYLEBOOK genome block")
    elif a.cmd == "vendor-index":
        from .index import vendor_index
        print(vendor_index())
    elif a.cmd == "sfx-index":
        from .sfxlib import catalog, default_folders
        out = catalog([Path(x) for x in a.folders] if a.folders else default_folders())
        print(f"{len(out.read_text().splitlines()) - 1} sounds -> {paths.rel(out)}")
    elif a.cmd == "sfx":
        from .sfxlib import search
        try:
            for line in search(a.words, a.commercial):
                print(line)
        except FileNotFoundError as e:
            print(e, file=sys.stderr)
            return 1
    elif a.cmd == "sfx-fetch":
        from .sfxlib import catalog, default_folders, fetch_mixkit
        r = fetch_mixkit(a.only.split(",") if a.only else None, a.force)
        print(f"fetched {r['fetched']} ({r['total']} in {r['dir']})" + (f"; failed: {r['failed']}" if r["failed"] else ""))
        out = catalog(default_folders())
        print(f"catalogue: {len(out.read_text().splitlines()) - 1} sounds -> {paths.rel(out)}")
        return 1 if r["failed"] else 0
    elif a.cmd == "clone":
        from .clone import pipeline
        slug = a.slug or paths.slugify(Path(a.src).stem if not a.src.startswith("http") else a.src.rsplit("/", 1)[-1])
        res = pipeline.run(a.src, slug, brief=a.brief, author_mode=a.author, scene_seconds=a.scene_seconds,
                           revise=a.revise, workers=a.workers, render=not a.no_render, render_width=a.render_width,
                           model_name=a.model)
        if isinstance(res, Path):
            print(f"prompt packs -> {paths.rel(res)}\nAuthor projects/clones/{slug}/scenes/scene-XX.json for each "
                  f"scene (prompt.md has the rules + schema), then: pastiche clone-render {slug}")
        else:
            _clone_summary(res)
    elif a.cmd == "clone-render":
        from .clone import pipeline
        res = pipeline.finish(a.slug, pipeline.load_spec(a.slug, a.variant), render=not a.no_render,
                              render_width=a.render_width, variant=a.variant)
        _clone_summary(res)
    elif a.cmd == "clone-remix":
        from .clone import pipeline
        from .clone.remix import remix
        res = pipeline.finish(a.slug, remix(pipeline.load_spec(a.slug)), render=not a.no_render,
                              render_width=a.render_width, variant="house")
        _clone_summary(res)
    elif a.cmd == "copylook":
        from . import copylook
        if a.action == "make":
            look = copylook.make(a.src, a.name, frames=a.frames, describe=a.describe)
            print(f"{a.name}: {look['summary']}\n-> style/looks/{paths.slugify(a.name)}/ (look.json, generic.cube, reference.jpg)")
        elif a.action == "apply":
            r = copylook.apply(a.look, a.clip, a.out, strength=a.strength, generic=a.generic, grain=a.grain,
                               vignette=not a.no_vignette)
            print(json.dumps(r, indent=1))
        elif a.action == "split":
            print(copylook.split_still(a.clip, a.look, a.out, at=a.at, strength=a.strength))
        else:
            for lk_ in copylook.list_looks():
                print(f"{lk_['name']:<28} {lk_['summary']}")
    elif a.cmd == "editlog":
        from .editlog import run as editlog_run
        print(paths.rel(editlog_run(a.slug, a.model)))
    elif a.cmd == "gemini":
        from .gemini import status
        st = status()
        if not st["key"]:
            print(f"no key: add GEMINI_API_KEY=... to {paths.ROOT / '.env'} (gitignored); get one at https://aistudio.google.com/apikey")
            return 1
        print(f"key: present · pro: {st['pro']} · flash: {st['flash']}" + (f" · error: {st['error']}" if st["error"] else ""))
        return 1 if st["error"] else 0
    elif a.cmd == "topics":
        from .topics import scout
        md, ranked, errors = scout(limit=a.limit, out_dir=Path(a.out) if a.out else None)
        if a.json:
            from dataclasses import asdict
            print(json.dumps([asdict(s) for s in ranked], indent=1, ensure_ascii=False))
        else:
            for i, s in enumerate(ranked, 1):
                print(f"{i:>2}. {s.score:>5}  {s.source:<14} {s.title[:90]}")
            for e in errors:
                print(f"feed note: {e}", file=sys.stderr)
            print(f"-> {paths.rel(md)}")
        return 0 if ranked else 1
    elif a.cmd == "ani":
        from .topics import search_ani
        got = search_ani(" ".join(a.words), a.days, a.limit)
        for s in got:
            print(f"{s.published[:10] or '?':<10}  {s.title}\n            {s.url}")
        print(f"{len(got)} ANI headlines, last {a.days} days", file=sys.stderr)
        return 0 if got else 1
    elif a.cmd == "audience":
        from . import audience
        if a.audience_cmd == "report":
            f, txt = audience.report()
            print(txt + f"-> {paths.rel(f)}")
            return 0
        vals = {m: getattr(a, m) for m in audience.METRICS}
        title = a.title
        if a.platform == "yt" and a.url:
            pub = audience.youtube_stats(a.url)
            title = title or pub.pop("title")
            vals.update({k: v for k, v in pub.items() if k in vals and vals[k] is None})
        try:
            row = audience.log(a.slug, a.platform, title=title, hook=a.hook, theme=a.theme, url=a.url, date=a.date, **vals)
        except ValueError as e:
            print(f"not logged: {e}", file=sys.stderr)
            return 1
        print(json.dumps(row, ensure_ascii=False))
    elif a.cmd == "diary":
        from .housekeeping import diary
        print(paths.rel(diary(a.title, a.body)))
    elif a.cmd == "budget":
        from .housekeeping import budget
        ok, report = budget()
        print(report)
        return 0 if ok else 1
    elif a.cmd == "doctor":
        from .housekeeping import doctor
        bad = 0
        for name, ok, fix in doctor():
            print(f"{'ok  ' if ok else 'MISS'} {name}" + ("" if ok else f"   -> {fix}"))
            bad += not ok
        print(f"{bad} missing")
        return 1 if bad else 0
    return 0


def _clone_summary(res) -> None:
    print(f"\n{res.slug}: mean RGB-SSIM {res.mean:.3f} over {len(res.scores)} scene(s), {len(res.spec.layers)} layers")
    for k, v in res.files.items():
        print(f"  {k:<8} {v}")
    for w in res.warnings[:8]:
        print(f"  ! {w}")
    print(f"  report   projects/clones/{res.slug}/report{'.house' if res.spec.title.endswith('(house)') else ''}.md")


if __name__ == "__main__":
    sys.exit(main())
