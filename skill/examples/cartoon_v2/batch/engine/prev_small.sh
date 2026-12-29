#!/bin/bash
# preview sheet + small copy for each ep dir given
for d in "$@"; do python3 $(dirname $0)/preview.py $d >/dev/null 2>&1 && python3 -c "
from PIL import Image; im=Image.open('$d/prev/sheet.png'); im.resize((im.width*11//20, im.height*11//20)).save('$d/prev/small.png')"; echo "$d done"; done
