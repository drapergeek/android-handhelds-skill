#!/system/bin/sh
D=$1; shift
for p in "$@"; do
  s=${p%%=*}; l=${p#*=}; f=$D/gamelists/$s/gamelist.xml
  mkdir -p $D/gamelists/$s
  [ -f $f ] || printf '<?xml version="1.0"?>\n<gameList>\n</gameList>\n' > $f
  if grep -q '<alternativeEmulator>' $f; then
    sed -i "/<alternativeEmulator>/,/<\/alternativeEmulator>/s|<label>.*</label>|<label>$l</label>|" $f
  else
    sed -i "1a <alternativeEmulator>\n\t<label>$l</label>\n</alternativeEmulator>" $f
  fi
  echo "$s -> $l"
done
