# Halifax Family Hackathon — Intro Page

An animated landing page for the **Halifax Family Hackathon** (with CurioSeed and 4 Links Venture).

Live: https://wilberwh2011.github.io/HalifaxFamilyHackathon/
Event: https://canadahackathons.com/events/halifax-family-hackathon-with-curioseed

## The show (≈ 1 minute)

1. **START** button (browsers need a click before playing sound)
2. "HALIFAX FAMILY HACKATHON" title fades in, with the event link beneath
3. CurioSeed logo spins out of a dot and grows to half the screen
4. **Meet the Mentors** poster slides in → rocket flies along the dotted trail → each photo zooms to 2× and back
5. **Meet the Judges** poster, same effects
6. 4 Links Venture logo spins out of a dot and fills the page; music fades out
7. **Replay** button (or press **R**); **M** mutes

## Repo layout

```
index.html                 ← built, self-contained page (served by GitHub Pages) — don't edit by hand
src/template.html          ← the real source: HTML, CSS and animation JavaScript
scripts/build.py           ← embeds the assets into the template → index.html
scripts/prep_assets.py     ← one-time: cuts the rocket out of the posters, finds the dotted path
assets/                    ← original images and music
assets/generated/          ← output of prep_assets.py (posters without rocket, rocket.png, meta.json)
```

## Making changes

```bash
pip install pillow numpy scipy      # once

# edit src/template.html (timing, styles, text …)
python scripts/build.py             # regenerates index.html
start index.html                    # check it in the browser (Windows)

git add .
git commit -m "Describe the change"
git push                            # GitHub Pages updates in 1–2 minutes
```

- **Change the music:** put the new mp3 in `assets/` and update `MUSIC` at the top of `scripts/build.py`.
- **New poster images:** replace `assets/Mentors.png` / `assets/Judges.png` (same layout), then run
  `python scripts/prep_assets.py` before `build.py`.
- **Timing:** the sequence lives in the `play()` function near the end of `src/template.html`.

Music: `space.mp3` (royalty-free). Do not commit copyrighted tracks — the repo is public.
