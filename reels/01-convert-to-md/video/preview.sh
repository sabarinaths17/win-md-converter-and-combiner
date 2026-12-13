# usage: bash preview.sh name t1 t2 ...  -> out/name.png contact sheet
name=$1; shift
node stills.mjs "$@" >/dev/null || exit 1
i=0; for s in "$@"; do cp out/s_$s.png out/c_$(printf %02d $i).png; i=$((i+1)); done
ffmpeg -v error -y -i out/c_%02d.png -vf "tile=6x$(( (i+5)/6 )):padding=8:color=white" -frames:v 1 out/$name.png
rm out/c_*.png out/s_*.png
