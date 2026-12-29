# Super MAGFest 2027 schedule (unofficial)

One static page that shows the whole MAGFest schedule as a calendar: day tabs, a rooms-by-time grid, a list view for phones, category and content-warning filters, search, and add-to-calendar links for Google, Outlook and Apple.

It reads the public Guidebook data for the `mag2027` guide straight from the browser every time it loads, and again every 10 minutes or when you press Refresh. The last copy is kept in the browser for when con wifi is down.

## Hosting

Turn on GitHub Pages for this repo (Settings → Pages → deploy from branch `main`, folder `/`). There's no build step.

## Next year

Find the new guide's data file:

```
curl -s https://builder.guidebook.com/api/guidebook-web/<shortname>/ | python3 -c "import json,sys;print(json.load(sys.stdin)['jsonFilePath'])"
```

Then update `SRC` and the `mag2027` links in `index.html`, and the -05:00 time offset if the con isn't in winter.
