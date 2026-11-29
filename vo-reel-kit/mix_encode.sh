#!/bin/sh
# usage: sh mix_encode.sh <duration_s> <out.mp4>   (run inside the reel folder: vo_tight.wav, sfx.wav, seg0-3.mkv)
# Approved levels: SFX at volume=0.35 (about -6 dB vs the 2026-11-29 v1), no music, loudness -14 LUFS / -1.5 dBTP.
set -e
D=$1; F=$2
ffmpeg -y -v error -i vo_tight.wav -i sfx.wav -filter_complex "[0:a]aresample=48000,apad=whole_dur=$D[v];[1:a]volume=0.35[s];[v][s]amix=inputs=2:normalize=0:duration=first,atrim=0:$D[m]" -map "[m]" -c:a pcm_s24le mix_raw.wav
ffmpeg -hide_banner -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p' > ln.json
LN=$(python3 -I -c "import json;j=json.load(open('ln.json'));print(f\"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true\")")
ffmpeg -y -v error -i mix_raw.wav -af "$LN,aresample=48000" -c:a pcm_s24le mix.wav
printf "file 'seg0.mkv'\nfile 'seg1.mkv'\nfile 'seg2.mkv'\nfile 'seg3.mkv'\n" > segs.txt
ffmpeg -y -v error -f concat -safe 0 -i segs.txt -i mix.wav -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset slow -crf 14 -profile:v high -level 4.2 -r 30 -g 60 -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 320k -ar 48000 -movflags +faststart -t "$D" "$F"
# QA
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames:format=duration -of compact "$F"
ffmpeg -hide_banner -nostats -i "$F" -vf "blackdetect=d=0.1:pix_th=0.05,freezedetect=n=0.0005:d=1.5" -af ebur128=peak=true -f null - 2>&1 | grep -E "black_start|freeze_start|^ +I:|^ +Peak:" || true
