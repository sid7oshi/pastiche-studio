# KNOCK-ON EP02: fetched assets (media lives in `media/knockon-ep02/`, gitignored)
Fetched 2026-12-06 with Gato's OK. All © Rockstar Games / Take-Two: **not licensed**, fair-use commentary only (rules in brief.md).

| file | what | source | spec |
|---|---|---|---|
| rockstar/gta6_trailer1_video.mp4 | Grand Theft Auto VI Trailer 1 (4 Dec 2023), **video only, no audio** | youtube.com/watch?v=QdBZY2fkU-0 (Rockstar Games channel) | H.264 1920×1080 30 fps, 90.0 s, 37.8 MB |
| rockstar/gta6_trailer2_video.mp4 | Grand Theft Auto VI Trailer 2 (6 May 2025), **video only, no audio** | youtube.com/watch?v=VQRLujxTm3c (Rockstar Games channel) | H.264 1920×1080 30 fps, 166.7 s, 53.0 MB, letterboxed |
| rockstar/gta6_cover_art_landscape.jpg | file Rockstar labels "Official Cover Art Landscape"; it's actually the logo lockup on dark | rockstargames.com/VI/media (official) | 3840×2160 |
| rockstar/gta6_keyart_jason_lucia_14.jpg | Jason & Lucia key art (club, neon purple) | rockstargames.com/VI/media | 3840×2160 |
| rockstar/gta6_vice_city_27.jpg | Vice City skyline at dusk | rockstargames.com/VI/media | 3840×2160 |
| rockstar/gta6_logo_vi.png | "VI" logo, transparent | rockstargames.com/VI/media | 807×540 |

Re-fetch (trailers): `uvx yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]" -o <name>.mp4 <url>` (video-only on purpose: never use trailer audio).
