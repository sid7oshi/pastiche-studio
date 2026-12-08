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
| Mixkit "Lo-Fi 02" (Lily J), music #764 | https://assets.mixkit.co/music/764/764.mp3 | Mixkit Free Music licence | yes (within terms) | media/music/mixkit-lo-fi-02.mp3 (+ Knock On/public/audio/music.mp3) | Knock-On EP01 bed |
| Photo "Datacenter Server Racks" by Carl Lender | https://commons.wikimedia.org/wiki/File:Datacenter_Server_Racks_(22370909788).jpg | CC BY 2.0 | yes, credit required | Knock On/src_assets/broll | on-screen credit given in EP01 |
| Photo "Rear of rack at NERSC data center - closeup" by Derrick Coetzee | https://commons.wikimedia.org/wiki/File:Rear_of_rack_at_NERSC_data_center_-_closeup.jpg | CC0 | yes | Knock On/src_assets/broll | credited anyway |
| Anton, Prata, Manrope (Google Fonts) | ~/Library/Fonts | SIL OFL 1.1 | yes | Knock On/public/fonts | Knock-On type: Anton caps / Prata numbers / Manrope captions |
| Natural Earth via world-atlas (npm) | https://github.com/topojson/world-atlas | public domain data, ISC package | yes | node_modules | India drawn as land + pin only: no national borders (Indian map law) |
| Knock-On host character (Gemini-generated, Gato) | Gato via Gemini AI Studio | ? AI output; likeness resembles John Lennon | **?** | Knock On/src_assets | redesign away from a real person's likeness before monetised use |
| Photo "P20220520CS-0484" (Samsung Pyeongtaek cleanroom), White House photo | https://commons.wikimedia.org/wiki/File:P20220520CS-0484_(52195348752).jpg | Public domain (US Gov work) | yes; crop shows no people | Knock On/public/img/fab_cleanroom.jpg | EP01 v2 fab card, credited |
| Photo "SK Hynix DDR5 Tall MRDIMM" by 4300streetcar | https://commons.wikimedia.org/wiki/File:SK_Hynix_DDR5_Tall_MRDIMM.jpg | CC BY 4.0 | yes, credit required | Knock On/public/img/ram_ddr5.jpg | EP01 v2 RAM sticks + memory card, on-screen credit |
| Photo "Front of the Redmi 15C" by JGBlue1509 | https://commons.wikimedia.org/wiki/File:Front_of_the_Redmi_15C.jpg | CC0 | yes | Knock On/public/img/phone_redmi.jpg | EP01 v2 hook phone + PHONES card; shows the Xiaomi UI, fine for editorial |
| Inter (Rasmus Andersson, Google Fonts) | https://github.com/google/fonts/tree/main/ofl/inter | SIL OFL 1.1 | yes | Knock On/public/fonts/Inter-Variable.ttf | Knock-On kinetic captions (v2) |
| Natural Earth 10m admin-0, India point of view | https://www.naturalearthdata.com/ (ne_10m_admin_0_countries_ind) | Public domain | yes | Knock On/src/india_pov.json | India fill on maps matches the official Indian boundary |
| ElevenLabs voice "Hartley" (eleven_v4), EP01 VO take B | ElevenLabs Creative, flow 3oFGLGoB1F33wiQnqxB2 | ElevenLabs **free tier**: non-commercial, attribution required | **no** (until a paid plan) | Knock On/vo/takes, public/audio/vo.wav | regenerate on a paid plan before any monetised upload; credited "VOICE: ElevenLabs" |
| Grand Theft Auto VI key art, cover art, Trailers 1–2 (Rockstar Games / Take-Two) | Rockstar Newswire; Rockstar's official YouTube | © Take-Two, **not licensed**; used as fair-use commentary | **no** | media/knockon-ep02/rockstar/ (gitignored; list in projects/knockon-ep02/assets.md) | KNOCK-ON EP02: clips ≤3 s, ~8 s total, muted (never trailer audio), framed + halftone, credited on screen + in the description; expect Content ID |
| Photo "Mars Valles Marineris" (Viking orbiter mosaic), NASA / USGS | https://commons.wikimedia.org/wiki/File:Mars_Valles_Marineris.jpeg | Public domain (NASA) | yes | Knock On/public/img/mars_pd.jpg | EP03 Mars card, kundli planet chip, red-washed CURSED backdrop; credited |
| Photo "Old Peepal tree (Ficus religiosa) at Kummaripalem 01" by Adityamadhav83 | https://commons.wikimedia.org/wiki/File:Old_Peepal_tree_(Ficus_religiosa)_at_Kummaripalem_01.jpg | CC BY-SA 3.0 | yes, credit + share-alike on the adapted image | Knock On/public/img/peepal_cc.jpg | EP03 "marry a tree" card (real garland cut-out hung over it); credited |
| Photo "Supreme Court of India 01" by Subhashish Panigrahi | https://commons.wikimedia.org/wiki/File:Supreme_Court_of_India_01.jpg | CC BY-SA 4.0 | yes, credit + share-alike | Knock On/public/img/supremecourt_cc.jpg | EP03 STAYED card; credited |
| Photo "A fancy Indian wedding taking place in Puducherry" by Matthew T Rader | https://commons.wikimedia.org/wiki/File:A_fancy_Indian_wedding_taking_place_in_Puducherry,_Tamil_Nadu,_India.jpg | CC BY-SA 4.0 | yes, credit + share-alike | Knock On/public/img/wedding_cc.jpg | EP03 hook + 52 LAKH cards; people small, never labelled "cursed"; credited |
| Photo "Saat phere" by Bhumish143 | https://commons.wikimedia.org/wiki/File:Saat_phere.jpg | CC BY-SA 4.0 | yes, credit + share-alike | Knock On/public/img/phere_cc.jpg | EP03 CANCEL backdrop, cropped to hands + sacred fire only (no faces); credited |
| Photo "Garlands on the tree" by Julyroy (marigold garlands hung on a trunk) | https://commons.wikimedia.org/wiki/File:Garlands_on_the_tree.jpg | CC0 | yes | Knock On/public/img/garland_cc0.png (Apple Vision cut-out, `Knock On/tools/cutout.swift`) | EP03 "marry a tree" card: replaces the drawn garland (Gato 2026-12-08: real assets, even for props); credited anyway |
| Mixkit "Hip Hop 03" (music #739) | https://assets.mixkit.co/music/739/739.mp3 | Mixkit Free Music licence | yes (within terms) | media/music/mixkit-739.mp3 (+ Knock On/public/audio/ep03_bed.mp3) | KNOCK-ON EP03 bed, 96 bpm, ducked 20 LU under the VO |
| ElevenLabs voice "Hartley" (eleven_v4), EP03 take A | ElevenLabs Creative, flow xaouojq2yuATzIrApJLj | ElevenLabs **free tier**: non-commercial, attribution required | **no** (until a paid plan) | Knock On/vo/ep03/takes, public/audio/ep03_vo.wav | regenerate on a paid plan before any monetised upload |
