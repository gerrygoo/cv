# cv.ggo.blue

My CV as one plain HTML file, on GitHub Pages.

`index.html` is generated; don't edit it. The source is a note in my Obsidian vault. A systemd timer
runs `publish.sh`, which builds the page with `build.py` and pushes it when it changed.
Everything under the note's "Not on the website" heading is left out, and the build stops if that heading is missing.

    python3 -m unittest        # tests
    ./publish.sh now           # publish without waiting for the timer

CNAME record: `cv` -> `gerrygoo.github.io`.
