#!/usr/bin/env python3
"""
Embed the Elowelle videos into the HTML as Base64 so the page is one standalone file.

Folder layout (all next to this script):

    Elowelle_A_Journey_We_Share.html
    embed_videos.py
    videos/
        hero.mp4         top banner video
        welcome-1.mp4    Welcome screen 1  ("Welcome to Elowelle.")
        welcome-2.mp4    Welcome screen 2  ("An enjoyable journey, together.")
        welcome-3.mp4    Welcome screen 3  ("Play together. Grow together.")

Run:

    python3 embed_videos.py

Output: Elowelle_standalone.html  (no external links, double-click to play)

Options:
    --html  path/to/page.html     (default: Elowelle_A_Journey_We_Share.html)
    --videos path/to/folder       (default: videos)
    --out   path/to/output.html   (default: Elowelle_standalone.html)
"""
import argparse
import base64
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--html', default=os.path.join(HERE, 'Elowelle_A_Journey_We_Share.html'))
    ap.add_argument('--videos', default=os.path.join(HERE, 'videos'))
    ap.add_argument('--out', default=os.path.join(HERE, 'Elowelle_standalone.html'))
    a = ap.parse_args()

    html = open(a.html, encoding='utf-8').read()
    refs = sorted(set(re.findall(r'src="(videos/[^"]+\.(?:mp4|webm|mov))"', html)))
    if not refs:
        sys.exit('No videos/... references found in the HTML. Nothing to embed.')

    mime = {'mp4': 'video/mp4', 'webm': 'video/webm', 'mov': 'video/mp4'}
    missing, total = [], 0
    for ref in refs:
        path = os.path.join(a.videos, os.path.basename(ref))
        if not os.path.isfile(path):
            missing.append(path)
            continue
        raw = open(path, 'rb').read()
        total += len(raw)
        uri = 'data:%s;base64,%s' % (mime[ref.rsplit('.', 1)[1].lower()], base64.b64encode(raw).decode())
        html = html.replace('src="%s"' % ref, 'src="%s"' % uri)
        print('embedded %-16s %6.1f MB' % (os.path.basename(ref), len(raw) / 1048576))

    if missing:
        print('\nMissing files (left as-is in the output):')
        for m in missing:
            print('  -', m)

    open(a.out, 'w', encoding='utf-8').write(html)
    size = os.path.getsize(a.out) / 1048576
    print('\nwrote %s  (%.1f MB; Base64 adds about 33%% to the video size)' % (a.out, size))
    if size > 60:
        print('Tip: the file is large. Shrink each video first, e.g.\n'
              '  ffmpeg -i in.mp4 -vf scale=-2:720 -an -c:v libx264 -crf 28 -preset slow -movflags +faststart out.mp4')
    sys.exit(1 if missing else 0)


if __name__ == '__main__':
    main()
