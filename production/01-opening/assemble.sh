#!/usr/bin/env bash
# Assemble the 15s opening: shot1 (0..CUT) + shot2 (8s), ambience + optional score + narration,
# fade to black at the end, optional title. Output: out/opening.mp4 (1920x1080, 24 fps).
set -euo pipefail
cd "$(dirname "$0")"

CUT="${CUT:-7}"            # seconds of shot 1 to keep (hard cut)
SHOT2="${SHOT2:-8}"        # seconds of shot 2 to keep
N1_AT="${N1_AT:-1.5}"      # narration line 1 start (s)
N2_AT="${N2_AT:-9.5}"      # narration line 2 start (s)
TITLE="${TITLE:-}"         # optional title text on the black end frame
TITLE_AT="${TITLE_AT:-12.8}"
FONT="${FONT:-$(fc-match -f '%{file}' 'serif:bold' 2>/dev/null || true)}"
AMB_VOL="${AMB_VOL:-0.8}"; SCORE_VOL="${SCORE_VOL:-0.6}"; VO_VOL="${VO_VOL:-1.0}"

for f in clips/shot1.mp4 clips/shot2.mp4 audio/narration1.wav audio/narration2.wav; do
  [ -f "$f" ] || { echo "Missing $f (see README.md)"; exit 1; }
done
command -v ffmpeg >/dev/null || { echo "ffmpeg is required"; exit 1; }

TOTAL=$(awk "BEGIN{print $CUT+$SHOT2}")
FADE_START=$(awk "BEGIN{print $TOTAL-2.2}")
has_audio() { [ -n "$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$1")" ]; }

inputs=(-i clips/shot1.mp4 -i clips/shot2.mp4 -i audio/narration1.wav -i audio/narration2.wav)
next=4
score_idx=""
if [ -f audio/score.wav ]; then inputs+=(-i audio/score.wav); score_idx=$next; next=$((next+1)); fi
inputs+=(-f lavfi -t "$TOTAL" -i anullsrc=r=48000:cl=stereo); silent=$next

norm="scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=24,setsar=1,format=yuv420p"
a1="[0:a]"; has_audio clips/shot1.mp4 || a1="[$silent:a]"
a2="[1:a]"; has_audio clips/shot2.mp4 || a2="[$silent:a]"

title=""
if [ -n "$TITLE" ]; then
  [ -n "$FONT" ] || { echo "No font found; set FONT=/path/to/font.ttf"; exit 1; }
  esc=$(printf '%s' "$TITLE" | sed "s/[\\:']/\\\\&/g")
  title=",drawtext=fontfile='$FONT':text='$esc':fontsize=78:fontcolor=white:x=(w-tw)/2:y=(h-th)/2:alpha='if(lt(t,$TITLE_AT),0,min(1,(t-$TITLE_AT)/0.8))'"
fi

fc="[0:v]trim=0:$CUT,setpts=PTS-STARTPTS,$norm[v1];"
fc+="[1:v]trim=0:$SHOT2,setpts=PTS-STARTPTS,$norm[v2];"
fc+="[v1][v2]concat=n=2:v=1:a=0,fade=t=in:st=0:d=1,fade=t=out:st=$FADE_START:d=2$title[v];"
fc+="${a1}atrim=0:$CUT,asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=1[x1];"
fc+="${a2}atrim=0:$SHOT2,asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[x2];"
fc+="[x1][x2]concat=n=2:v=0:a=1,volume=$AMB_VOL[amb];"
fc+="[2:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay=$(awk "BEGIN{print int($N1_AT*1000)}"):all=1,volume=$VO_VOL[n1];"
fc+="[3:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay=$(awk "BEGIN{print int($N2_AT*1000)}"):all=1,volume=$VO_VOL[n2];"
mix="[amb][n1][n2]"; n=3
if [ -n "$score_idx" ]; then
  fc+="[$score_idx:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:$TOTAL,volume=$SCORE_VOL[sc];"
  mix+="[sc]"; n=4
fi
fc+="${mix}amix=inputs=$n:duration=first:normalize=0,atrim=0:$TOTAL,afade=t=out:st=$(awk "BEGIN{print $TOTAL-1}"):d=1,alimiter=limit=0.89[a]"

mkdir -p out
ffmpeg -y -hide_banner -loglevel warning "${inputs[@]}" -filter_complex "$fc" \
  -map "[v]" -map "[a]" -t "$TOTAL" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 256k -movflags +faststart out/opening.mp4
echo "Wrote out/opening.mp4 (${TOTAL}s)"
