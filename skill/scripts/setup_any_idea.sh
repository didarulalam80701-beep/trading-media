#!/usr/bin/env bash
# any-idea skill (pinned commit) + local three.js + software-GL browser, so it renders in the cloud
A=codewithnishant-git/any-idea; S=/root/.claude/skills/any-idea; T=$S/assets/template
mkdir -p /root/.local/bin
(rm -rf /tmp/ai && git clone -q https://github.com/$A.git /tmp/ai && git -C /tmp/ai checkout -q 3a93ef6b01352df15ebe8b168d2949c2434cb277 \
 && rm -rf $S && mkdir -p $S && cp -r /tmp/ai/skills/any-idea/. $S/ && cd /tmp/ai && npm pack -s three@0.187.0 && tar xzf three-*.tgz \
 && mkdir -p $T/vendor/three && cp package/build/three.module.js package/build/three.core.js $T/vendor/three/ \
 && cp -r package/examples/jsm $T/vendor/three/ && sed -i -E 's#https://cdn[^"]*(three.module.js)#./vendor/three/\1#; s#https://cdn[^"]*jsm/#./vendor/three/jsm/#' $T/index.html \
 && printf '\n## In this cloud\nCopy all of assets/template (with vendor/) into PROJECT. Run scripts with ANY_IDEA_BROWSER=/root/.local/bin/headless-shell-anyidea\n' >> $S/SKILL.md \
 && printf '#!/bin/sh\nexec /opt/pw-browsers/chromium_headless_shell --no-sandbox --use-angle=swiftshader --enable-unsafe-swiftshader "$@"\n' \
  > /root/.local/bin/headless-shell-anyidea && chmod +x /root/.local/bin/headless-shell-anyidea) || echo "any-idea setup failed: use the normal pipeline"
