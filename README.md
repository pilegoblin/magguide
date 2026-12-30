# Super MAGFest 2027 schedule (unofficial)

One static page that shows the whole MAGFest schedule as a calendar: day tabs, a rooms-by-time grid, a list view for phones, category and content-warning filters, search, and add-to-calendar links for Google, Outlook and Apple.

It reads the public Guidebook data for the `mag2027` guide straight from the browser every time it loads, and again every 10 minutes or when you press Refresh. The last copy is kept in the browser for when con wifi is down.

## Venue map

The Map tab draws the Gaylord National as stacked 3D floors in the style of MAGFest's poster (National Harbor rooms, Ballroom level, Lobby, Lower Atrium & Exhibition Hall). Room positions come from Gaylord's own floor plans and are labelled with the 2027 Guidebook room uses. Glowing lines show which floors each escalator connects; tap one to jump to that floor. Layouts are compact and grid-aligned rather than to scale. Tap a room to see what's coming up there. Every event has a "Show on map" button. The RiverView Ballroom has no public plan, so its layout is approximate.

The layout lives in `tools/map_layout.py`. Edit its tables, then run `python3 tools/map_layout.py`: it rewrites the map data in `index.html` and warns about overlapping rooms or Guidebook locations that don't match exactly one room.

## Offline at the con

Open the page once on wifi before the con and add it to your home screen. After that:

- `sw.js` keeps the page, icons and fonts on the phone, so it opens with no signal at all.
- The schedule is saved in the browser and shown right away; the status line says when it was last checked.
- Refreshes ask Guidebook "has this changed?" (ETag), so an unchanged schedule costs ~0 bytes instead of 2.4 MB.

Phones show their saved copy of the page first and update it in the background, so a change to `index.html` shows up on the second open after it's pushed.

## Hosting

Turn on GitHub Pages for this repo (Settings → Pages → deploy from branch `main`, folder `/`). There's no build step.

## Next year

Find the new guide's data file:

```
curl -s https://builder.guidebook.com/api/guidebook-web/<shortname>/ | python3 -c "import json,sys;print(json.load(sys.stdin)['jsonFilePath'])"
```

Then update `SRC` and the `mag2027` links in `index.html`, and the -05:00 time offset if the con isn't in winter.
