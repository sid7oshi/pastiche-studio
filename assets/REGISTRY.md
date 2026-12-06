# Asset & licence registry

Every external asset (SFX, music, LUT, plugin, preset, font, stock, overlay) gets a row BEFORE it's used.
`client-safe` = may appear in paid or monetised work. When unsure, write `?` and don't use it in client work.

| asset | source | licence | client-safe | where it lives | notes |
|---|---|---|---|---|---|
| BBC Sound Effects archive | https://sound-effects.bbcrewind.co.uk | RemArc licence: personal, educational, research | **no** | download per sound into `media/sfx/bbc/` | school/personal projects only. Must credit "BBC Sound Effects" |
| Quick Chromatic Aberration 3 (AE) | Gumroad (Gato buys/downloads) | per-seller EULA | check EULA | AE Plug-ins / Presets folder | fallback: channel offset 1–2 px via Shift Channels/Lumetri, edges only |
| resourceboy.com packs | https://resourceboy.com | varies per pack (many "free for commercial use") | per pack | `media/packs/resourceboy/` | log each pack separately with its own licence line |
| Gato's existing SFX folder | ~/Desktop/SFX (indexed in assets/sfx/catalog.tsv) | unknown per file | ? | local | trace the source of any sound before client use |
| Mixkit SFX/music (via ghost-editor library_restore) | https://mixkit.co | Mixkit free licence | yes (within terms) | ghost-editor library | only if that library is installed |
| Fluent emoji (via ghost-editor) | Microsoft | MIT | yes | ghost-editor library | |
| Adobe Fonts | Creative Cloud | Adobe Fonts licence (sync for video OK) | yes | CC | preferred source for the house serif/grotesk |
| Adobe Stock | Creative Cloud | standard licence per asset | yes once licensed | | |
| Whisper large-v3-turbo (mlx) | Hugging Face mlx-community | MIT | n/a (tool) | ~/.cache/huggingface | |
