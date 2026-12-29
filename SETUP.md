# Profile maintenance

`README.md` is a stack of edge-to-edge SVG strips in `assets/sky/` that join
into one night sky. Everything is built locally and committed by hand; there
are no scheduled jobs.

## Change the text or projects

1. Edit `config.yml` (intro, links, projects).
2. Rebuild:

   ```bash
   python -m pip install -r requirements.txt
   python scripts/film/sky.py       # draws the strips
   python scripts/build_readme.py   # writes README.md
   ```

3. Check the page, then commit.

The detailed stats link, streak and contribution graph use third-party
services, coloured to match the sky (`#050d17`). If one stops responding,
remove or swap its image in `README.template`. The language counts are set by
hand in `config.yml`.

At widths up to 700px the profile uses the larger type in the `-m` strips,
shorter project summaries, a narrower live streak card and a separate mobile title layout. Both title
layouts have a still version for visitors who prefer reduced motion.
The chart opens at full size from a link on phones to avoid illegible axes.
The README build versions each local SVG URL by content to avoid stale images.
The language bars show the share of repositories with each primary language.

## Change the tech stack

Edit `scripts/film/tools.py`. A new tool needs a logo in `scripts/film/logos/`
(from simpleicons.org), a colour in `icons.py`, and a render:
`python icons.py 320 64 <name>`. Update `stack` in `config.yml` too, since it
is the text screen readers use.

## Re-film the footage

Only needed to change the sea, sky or project images. From `scripts/film/`:

```bash
gcc -O3 -march=native -ffast-math sea.c -o sea -lm
python hero.py       # opening loop
python scenes.py     # project screens, from stills/<scene>.png
python closing.py    # closing shot
```

The typeface is Archivo (SIL Open Font License, in `scripts/film/fonts/`).
