# Unplanned Podcasts

A home for independently curated podcast feeds. The first collection, **Unplanned**, brings together three seasons of EconTalk conversations about people, power, discovery, and institutions.

**36 main episodes + 10 optional companions.** Each entry includes an original editorial introduction and credits the original show. Audio links point directly to the publisher; this repository does not store or re-upload recordings.

## Listen

Once GitHub Pages is enabled, the directory is at:

https://bradjb911-creator.github.io/Unplanned_Hub/

| Feed | Episodes | RSS URL |
| --- | ---: | --- |
| Full three-season collection | 36 | https://bradjb911-creator.github.io/Unplanned_Hub/feeds/unplanned.xml |
| Season 1 — People, Power, and a Good Life | 16 | https://bradjb911-creator.github.io/Unplanned_Hub/feeds/season-1.xml |
| Season 2 — Decisions, Discovery, and Better Solutions | 9 | https://bradjb911-creator.github.io/Unplanned_Hub/feeds/season-2.xml |
| Season 3 — Freedom, Prosperity, and Institutions | 11 | https://bradjb911-creator.github.io/Unplanned_Hub/feeds/season-3.xml |
| Optional companions | 10 | https://bradjb911-creator.github.io/Unplanned_Hub/feeds/companions.xml |
| One-episode test | 1 | https://bradjb911-creator.github.io/Unplanned_Hub/feeds/sample.xml |

In Apple Podcasts, go to **Library → ⋯ → Follow a Show by URL**, then paste the chosen HTTPS feed URL. The directory also includes Apple Podcasts launch links; if a browser does not pass those links to the app, use the HTTPS URL directly.

## Publish with GitHub Pages

Open this repository’s **Settings → Pages**. Under **Build and deployment**, choose **Deploy from a branch**, select **main** and **/ (root)**, then save. No custom domain or paid podcast host is required for these static feed files.

The repository and feed URLs are public. The RSS `itunes:block` tag requests exclusion from Apple’s public directory; it does not restrict access to anyone holding a feed URL.

## Update the collection

1. Edit `episodes.json` for episode order, descriptions, source credits, and audio metadata. Keep each `source_url` stable so generated episode GUIDs remain stable.
2. Run `python3 scripts/build.py`.
3. Run `python3 scripts/validate.py`.
4. Commit the manifest and generated files. Pages republishes them from `main`.

The build scripts use Python’s standard library and do not require API keys. Source release dates, audio sizes, explicit flags, and durations came from EconTalk’s official RSS feed at https://feeds.simplecast.com/wgl4xEgL. The combined feed uses Apple’s serial-show season and episode tags; separate season feeds are also available for apps that interpret ordering differently.

## Files

- `episodes.json`: editable catalog and publisher metadata.
- `episode-guide.md`: full season list, editorial copy, and reusable writing style.
- `feeds/`: the six generated RSS files.
- `assets/cover.jpg`: Unplanned cover artwork, exported as a 1400 × 1400 JPEG (petrol teal artwork).
- `index.html`: public directory with subscription links and expandable episode descriptions.
- `scripts/build.py`, `scripts/validate.py`: rebuild and validation tools.

To add a different podcast collection, give it its own uniquely named RSS file under `feeds/` and add it to the directory. Keep published URLs stable so subscriptions continue working.

## Attribution

This is an independent collection, not an official EconTalk publication. Original recordings, transcripts, episode titles, and publisher metadata remain with their respective owners. Nothing in this repository grants rights to redistribute original recordings. The introductions are editorial summaries; they do not imply endorsement by the original guests or publisher.
