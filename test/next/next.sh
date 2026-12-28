#!/bin/bash
# next.sh NAME SECONDS LUA [SCENARIO LINE ...]: the program on the Next, in
# Pinesy, from a new copy of the SD card. The log and the snapshots go to
# build/test/next/NAME. No sound card is used.
cd "$(dirname "$0")/../.." || exit 1
: "${PINESY_HARNESS:?set PINESY_HARNESS to the folder of pinesy-harness}"
: "${PINESY_HARNESS_IMAGES:?set PINESY_HARNESS_IMAGES to a folder for the copies of the SD card}"
name=$1 seconds=$2; export WILF_DO=$3; shift 3
build=$PWD/${WILF_BUILD:-build/${BUILD_TYPE:-debug}}
out=$PWD/build/test/next/$name; rm -rf "$out"; mkdir -p "$out"
export WILF_NEX=$build/KokotoniWilf.nex WILF_MAP=$build/tmp/KokotoniWilf.map WILF_DIR=$PWD WILF_LOG=$out/log
export PINESY_HARNESS_PROBE=$PWD/test/next/next.lua PINESY_HARNESS_RUNS=$out/runs PINESY_HARNESS_IMAGES=$PINESY_HARNESS_IMAGES/$name
[ -n "$WILF_60" ] && WILF_50= || unset WILF_50
wifi=; [ -n "$WILF_NO_WIFI" ] && wifi='-rs232_esp ""'
cat > "$out/run.scn" <<S
put $WILF_NEX /wilf/WILF.nex
${WILF_NO_TAPE:+#}put $WILF_DIR/original/KOKOTONI.TAP /wilf/KOKOTONI.TAP
${WILF_50-#}autostart REG 5,68
autostart CD "/wilf"
autostart .nexload WILF.nex
${WILF_NETWORK:+#}no-network
${WILF_NETWORK:+#}mame -nothrottle $wifi
seconds $seconds
timeout ${LIMIT:-55}
S
for l in "$@"; do echo "$l" >> "$out/run.scn"; done
trap 'rm -f "$(readlink "$out/runs/run/latest/sd.img" 2>/dev/null)" "$PINESY_HARNESS_IMAGES"/*.img; rmdir "$PINESY_HARNESS_IMAGES" 2>/dev/null' EXIT
"$PINESY_HARNESS/run.py" "$out/run.scn" > "$out/out" 2>&1 || tail -5 "$out/out"
cat "$out/log"
