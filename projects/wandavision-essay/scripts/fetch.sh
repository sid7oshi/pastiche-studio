#!/bin/bash
# Fetch WandaVision + reference sitcom clips (coursework evidence; never published).
# usage: bash projects/wandavision-essay/scripts/fetch.sh  (run from repo root)
set -u
YT=tools/.venv/bin/yt-dlp
OUT=media/wandavision/src
mkdir -p "$OUT"
get() { # tag maxheight query
  local tag=$1 h=$2 q=$3
  ls "$OUT/$tag".* >/dev/null 2>&1 && { echo "skip $tag"; return; }
  $YT "ytsearch4:$q" --no-playlist --max-downloads 1 --match-filter "duration < 1300 & duration > 20" \
    -f "bv*[height<=$h][ext=mp4]+ba[ext=m4a]/bv*[height<=$h]+ba/b[height<=$h]" --merge-output-format mp4 \
    --write-info-json --no-write-comments -o "$OUT/$tag.%(ext)s" -q --no-warnings 2>&1 | tail -2
  echo "done $tag"
}
# --- WandaVision (1080 max)
get wv_intros 1080 "WandaVision all intros theme songs episodes"
get wv_commercials 1080 "WandaVision all commercials compilation"
get wv_trailer 1080 "WandaVision official trailer Disney+"
get wv_ep1_dinner 1080 "WandaVision episode 1 dinner Mr Hart choking stop it scene"
get wv_ep1_open 1080 "WandaVision episode 1 opening scene black and white"
get wv_ep2_magic 1080 "WandaVision episode 2 talent show magic act scene"
get wv_ep2_heli 1080 "WandaVision red toy helicopter scene episode 2"
get wv_ep2_bee 1080 "WandaVision beekeeper rewind for the children scene"
get wv_ep3_birth 1080 "WandaVision episode 3 twins birth scene"
get wv_ep3_geraldine 1080 "WandaVision Geraldine Ultron scene episode 3"
get wv_ep4_sword 1080 "WandaVision episode 4 SWORD watching sitcom on TV scene"
get wv_ep5_credits 1080 "WandaVision episode 5 Vision confronts Wanda end credits scene"
get wv_ep5_pietro 1080 "WandaVision Pietro arrives Evan Peters scene"
get wv_ep6_open 1080 "WandaVision episode 6 Halloween opening Billy Tommy"
get wv_ep6_vision 1080 "WandaVision Vision tries to leave Westview disintegrates scene"
get wv_ep7_confess 1080 "WandaVision episode 7 Wanda talking head confessional"
get wv_ep7_agatha 1080 "Agatha All Along reveal scene WandaVision"
get wv_ep8_sitcom 1080 "WandaVision young Wanda watching Dick Van Dyke Sokovia bomb scene"
get wv_ep8_grief 1080 "What is grief if not love persevering scene WandaVision"
get wv_ep8_hex 1080 "WandaVision Wanda creates the Hex Westview scene"
get wv_ep9_goodbye 1080 "WandaVision finale Wanda and Vision goodbye scene"
get wv_ep9_fight 1080 "WandaVision finale Wanda vs Agatha fight scene"
# --- reference sitcoms (720 max)
get ref_lucy 720 "I Love Lucy chocolate factory scene"
get ref_lucy_open 720 "I Love Lucy original opening 1951"
get ref_dvd 720 "The Dick Van Dyke Show opening ottoman"
get ref_bewitched 720 "Bewitched opening credits 1964 animated"
get ref_jeannie 720 "I Dream of Jeannie opening animated"
get ref_addams 720 "The Addams Family 1964 opening theme"
get ref_brady 720 "The Brady Bunch opening theme season 1"
get ref_aitf 720 "All in the Family opening Those Were The Days"
get ref_familyties 720 "Family Ties opening credits"
get ref_fullhouse 720 "Full House opening credits season 1"
get ref_growingpains 720 "Growing Pains opening theme"
get ref_malcolm 720 "Malcolm in the Middle opening Boss of Me"
get ref_freshprince 720 "Fresh Prince of Bel-Air opening theme"
get ref_friends 720 "Friends opening credits season 1"
get ref_modern 720 "Modern Family talking head interviews compilation"
get ref_office 720 "The Office Jim looking at camera compilation"
get ref_laughbox 720 "Charley Douglass laff box laugh track machine"
get ref_tv1950s 720 "1950s family watching television archival footage"
get ref_ads1950s 720 "1950s TV commercials compilation"
echo ALLDONE
