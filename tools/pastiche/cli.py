"""pastiche — command line for the Pastiche Studio editor.

  pastiche study <url|file> [--slug S] [--genre G] [--speech auto|off]   analyse a reference into style/references/
  pastiche fetch <url> [--genre G]                                       download only
  pastiche cuts <file>                                                   print cut list + pacing
  pastiche look <file>                                                   grade fingerprint + palette
  pastiche genome                                                        rebuild style/INDEX.md, genome.json, STYLEBOOK numbers
  pastiche vendor-index                                                  rebuild the third-party skill router
  pastiche sfx-index [folders...]                                        catalogue local SFX into assets/sfx/catalog.tsv
  pastiche sfx <words...>                                                search the SFX catalogue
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
    si.add_argument("folders", nargs="*", default=[str(Path.home() / "Desktop/SFX"), str(paths.ASSETS / "sfx")])
    sq = sub.add_parser("sfx")
    sq.add_argument("words", nargs="+")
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
        from .housekeeping import sfx_catalog
        out = sfx_catalog([Path(x) for x in a.folders])
        print(f"{len(out.read_text().splitlines()) - 1} sounds -> {paths.rel(out)}")
    elif a.cmd == "sfx":
        cat = paths.ASSETS / "sfx" / "catalog.tsv"
        if not cat.exists():
            print("no catalogue yet: run `pastiche sfx-index`", file=sys.stderr)
            return 1
        words = [w.lower() for w in a.words]
        for line in cat.read_text().splitlines()[1:]:
            if all(w in line.split("\t")[0].lower() for w in words):
                print(line)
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


if __name__ == "__main__":
    sys.exit(main())
