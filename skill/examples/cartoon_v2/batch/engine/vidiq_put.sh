#!/bin/sh
# usage: vidiq_put.sh <file> <size> <escaped_url> <content_type> <uploadId>   (same logic as vidIQ's localFile command)
set -u; F="$1"; N="$2"; U=$(printf "%b" "$3"); T="$4"; ID="$5"; S="${TMPDIR:-/tmp}/vidiq-upload-$ID"
c() { curl -q -sS -g --connect-timeout 30 "$@"; }
code() { tr -d "\r" | sed -n "s/^HTTP\/[0-9.]* \([0-9][0-9][0-9]\).*/\1/p" | tail -n 1; }
hdr() { tr -d "\r" | grep -i "^$1:" | tail -n 1 | sed "s/^[^:]*: *//"; }
X=$(c -m 60 -o /dev/null -D - -X POST -H "x-goog-resumable: start" -H "x-upload-content-type: $T" -H "x-upload-content-length: $N" -H "Content-Length: 0" "$U" | hdr location)
[ -n "$X" ] || { echo "no session"; exit 1; }
W=$(c -Y 1 -y 120 -o /dev/null -w "%{http_code}" -X PUT -T "$F" "$X")
echo "put $W"
