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

Each strip has a desktop version and a `-m` version for phones.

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
