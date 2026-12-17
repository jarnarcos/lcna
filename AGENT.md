# Daily update instructions (for the scheduled agent)

Goal: keep `index.html` a current, accurate English news page about the
Los Cerritos neighborhood of Long Beach, CA 90807 and its neighborhood
association (LCNA). The page is pulled onto the owner's web server from `main`.

## What to do each run

1. Set `updated` in `data/items.json` to today's date (America/Los_Angeles, YYYY-MM-DD).
2. Check sources (below) for anything new since the last run. Use WebFetch / WebSearch.
3. Add each genuinely new item to `data/items.json` (fields below). Do not duplicate:
   match on URL or on same event/topic. Update an existing item if details changed.
4. Remove items whose date is more than 120 days past (undated LCNA documents may stay).
5. Run `python3 build.py`, open `index.html` to check it is well-formed.
6. Commit with message `Daily update YYYY-MM-DD` (or `No changes YYYY-MM-DD` if only the date moved) and push to `main`.

Always commit and push, even with no new items, so the "Updated" date stays current.

## Sources, in priority order

- https://www.loscerritosna.org/ and its `/pages` and `/events` pages (official LCNA site)
- LCNA board agendas and minutes in Google Drive (see the section below)
- Eventbrite events organized by "Los Cerritos Neighborhood Association"
- RSS feeds: fetch each with WebFetch and scan items published since the last
  `updated` date. Most items will be citywide; keep only those that pass the
  relevance filter below.
  - Signal Tribune, Long Beach: https://sigtrib.com/category/news/long-beach/feed/
  - Long Beach Post, all news: https://lbpost.com/feed/
  - Long Beach Post, Bixby Knolls tag: https://lbpost.com/news/tag/bixby-knolls/feed/ (rarely updated)
  - Long Beach Watchdog: https://lbwatchdog.com/feed/
  - KTLA, Long Beach tag: the feed (https://ktla.com/tag/long-beach/feed/) refuses
    automated reads, so use WebSearch instead (e.g. `KTLA Long Beach Los Cerritos`,
    `KTLA Bixby Knolls`) and only use results that WebFetch can open.
- Signal Tribune (sigtrib.com), which covers Bixby Knolls, Cal Heights, Los Cerritos
- Long Beach Post (lbpost.com), Longbeachize, Press-Telegram
- City of Long Beach (longbeach.gov): Council District 8 and Public Works news,
  Los Cerritos Park, Bixby Knolls projects, traffic/roundabout/crosswalk projects
- Rancho Los Cerritos (rancholoscerritos.org) events

## LCNA board documents (Google Drive connector)

The public folder "LCNA Board Documents (public)" (id `1Es3DFqQWYuoJ1RnMkHVKOwZnyl_Qxv-e`)
has one subfolder per year named `LCNA Board Documents - YYYY`. The current year's
folder id is stored in `data/seen_docs.json` (`folder_2026`); in a new year, find
the new subfolder with `search_files` query `parentId = '<root id>'` and add it.

Each run:
1. `search_files` with `parentId = '<current year folder id>'` (and the previous
   year's folder during January).
2. For each file id NOT in `seen_docs.json` → `seen`: read it with `read_file_content`,
   then add its id to `seen`.
3. Agendas and minutes → one `lcna` item each (date = meeting date, url = the file's
   view URL, source "LCNA board documents"). Summarize the main topics and decisions
   in 1–3 sentences. A confirmed future meeting date → an `event` item.
4. Treasurer's reports: do not create items and do not publish figures.

Privacy: do not name private residents, addresses, phone numbers or emails found in
the documents. Refer to the board, committees and projects, not to individuals.
Neutrality matters doubly here: summarize decisions, never characterize board
members or candidates.

If the Google Drive tools are unavailable, skip this section and say so in the run summary.

## Relevance filter: important

The neighborhood is bounded by Virginia Country Club (north), the 405 (south),
the LA River (west) and Long Beach Blvd (east). Include items about that area,
the LCNA, Los Cerritos Park, Rancho Los Cerritos, Virginia Country Club, and
directly adjacent Bixby Knolls/Cal Heights matters that affect residents.

EXCLUDE look-alikes that are NOT this neighborhood:
- the City of Cerritos and "Los Cerritos Community News" (a Cerritos-area paper)
- Los Cerritos Center (a mall in Cerritos) and Los Cerritos Wetlands (SE Long Beach)
- lcna.org (an unrelated organization)

Skip crime blotter items unless they are a significant neighborhood event.
Never invent facts, dates or URLs. Only add an item when a fetched page supports it.

## Item fields

```json
{
  "id": "short-kebab-slug",
  "section": "lcna | event | nearby",
  "title": "Short headline",
  "date": "YYYY-MM-DD (event date or publication date; empty if unknown)",
  "end_date": "optional YYYY-MM-DD",
  "summary": "One or two plain sentences in your own words. No copied text.",
  "url": "https://source page",
  "source": "Publication or site name",
  "found": "YYYY-MM-DD (date this run added it)"
}
```

`section`: `lcna` = news from the association itself; `event` = a dated upcoming
event (shown under "Upcoming" until it passes); `nearby` = other neighborhood news.

## Tone

Neutral and factual. This is a news digest, not advocacy: no opinions, no
endorsements, nothing about board candidates beyond factual election notices
published by the LCNA itself.
