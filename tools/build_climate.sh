#!/bin/bash
# Download the GHCN-Daily records build_climate.py needs (about 850 MB), then build climate.bin.gz.
# Usage: tools/build_climate.sh WORK_DIR [FIRST_YEAR LAST_YEAR]
set -e
W=${1:?work dir}; Y0=${2:-2016}; Y1=${3:-2025}; B=https://noaa-ghcn-pds.s3.amazonaws.com
mkdir -p "$W/data"; cd "$W"
curl -s -o ghcnd-stations.txt $B/ghcnd-stations.txt
curl -s -o ghcnd-inventory.txt $B/ghcnd-inventory.txt
for y in $(seq $Y0 $Y1); do for e in PRCP SNOW TMAX TMIN WSF2 WSFG WT03 WT04 WT06; do
  mkdir -p data/$y/$e
  for k in $(curl -s "$B/?list-type=2&prefix=parquet/by_year/YEAR=$y/ELEMENT=$e/" | grep -o '<Key>[^<]*</Key>' | sed 's/<[^>]*>//g'); do
    f=data/$y/$e/$(basename $k); [ -s $f ] || curl -s --retry 4 -o $f "$B/$k"; done; done; echo "downloaded $y"; done
cd - >/dev/null
python3 "$(dirname "$0")/build_climate.py" "$W/data" "$(dirname "$0")/../climate.bin.gz" $Y0 $Y1
