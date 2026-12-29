# Studio LS — studiols.ch

Static site published with GitHub Pages. The source is `index.html` (French). `python3 build_i18n.py` generates `/`, `/en/`, `/de/` and `/it/` (requires Python with Beautiful Soup, and Node). Check the generated pages with `python3 build_i18n.py --check`.

## Add a film's four-language video

Use the film id from `FILMS` in `index.html`: `sea-bridge`, `gotthard`, `rack-railway` or `pisa`.

1. Copy the caption-free videos to the root as `<id>-clean.fr.mp4`, `<id>-clean.en.mp4`, `<id>-clean.de.mp4` and `<id>-clean.it.mp4`. Optionally copy the English video to `<id>-clean.mp4` as a fallback.
2. Copy the matching WebVTT subtitles to `subtitles/<id>.fr.vtt`, `subtitles/<id>.en.vtt`, `subtitles/<id>.de.vtt` and `subtitles/<id>.it.vtt`.
3. In `index.html`, update that film's entry in `FILM_MEDIA`, for example:

   ```js
   "gotthard":{src:"/gotthard-clean.fr.mp4",clean:true,sources:{fr:"/gotthard-clean.fr.mp4",en:"/gotthard-clean.en.mp4",de:"/gotthard-clean.de.mp4",it:"/gotthard-clean.it.mp4"}},
   ```

   Each page plays its own language and enables only that language's subtitles. Without a localized source, a clean film falls back to `/<id>-clean.mp4` (English voice). `clean:false` keeps the current video with burned-in captions.
4. Update `llms.txt` and, if needed, the poster and duration in `FILMS` and in the JSON-LD of `index.html`. Structured data automatically points to the localized video for films with `sources`.
5. Run `python3 build_i18n.py`, check all four pages, then open a pull request and merge it.
