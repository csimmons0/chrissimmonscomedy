---
name: populate-comedy-website
description: Populates the personal comedy website — shows, the copyright year, and explicit copy changes. Use whenever the user gives show dates, venue bookings, or asks to change the bio or contact details.
---

# Populating the comedy website

A static site with no JavaScript and no remote assets: `index.html` (Upcoming Shows), `about.html` (bio), `styles.css` (shared), `images/headshot.jpg`. The repository root is the deployed copy; `src/` is the master copy with the identity fields — stage name, home city, profession, bio, and contact — already hard-coded. Populate the root and leave `src/` alone unless the user asks for a template change.

This skill fills the remaining bracketed fields — shows, the copyright year, and ticket labels — with real facts and keeps the design intact. It is a fill-in skill, not a redesign skill.

## Ground rules

1. **The site is plain on purpose.** Copy states facts in complete, quiet sentences. No jokes, no wordplay, no asides, no cleverness — Chris had all of these removed deliberately. Restraint is the aesthetic.
2. **Never invent facts.** Names, dates, venues, addresses, ticket URLs, and bio sentences come from the user. A missing detail is a question to ask, not a blank to fill.
3. **Design is settled.** `styles.css` carries the layout: a compact vertical rhythm below the header, and one shared size, weight, and color for the venue and address lines. Edit it only when the user asks for a design change; never rename classes, add fonts, or add scripts.

## Placeholder map

| Token | Meaning |
| --- | --- |
| `[YEAR]` | Copyright year, both footers — the one placeholder that must be refreshed annually |
| `[VENUE NAME]` | Venue, one per show — `index.html` only |
| `[STREET ADDRESS]` | Venue street address, one per show — `index.html` only |
| `[CITY]` | Venue city in a show address — varies per show (Oakland, Walnut Creek, …) |
| `[DATE]` | Ticket `aria-label` only; goes with the real date once set |

Identity copy is no longer a placeholder. `src/` and the root both carry Chris Simmons, Oakland, the stand-up-comedian role, the bio sentences, and the Instagram DM contact. Do not turn these back into tokens.

Sample dates in the template (January–February 2027) model the format only, and live in `src/` by design. Populated shows carry the user's real dates.

## Bookings calendar

Show data comes from Chris's bookings calendar: a Proton Calendar ICS feed held in 1Password, Personal vault, item `my-bookings-calendar`, field `credential`. That field is the full subscribed-feed URL with its access keys — treat it as a secret: read it into a private temp file and never paste it into this repo, this skill, or a page.

```bash
op read --out-file /tmp/cs-bookings.url "op://Personal/my-bookings-calendar/credential"
curl -sSL "$(cat /tmp/cs-bookings.url)" -o /tmp/cs-bookings.ics
```

Refetch on every edit pass, then parse with the `calendar-feed-extraction` skill. In the feed, `SUMMARY` is the venue label, `LOCATION` carries the street address (drop state/ZIP on the page), and a ticket URL may sit in `DESCRIPTION`. Times are Pacific wall times; confirm call time versus show time before publishing.

## Show layout

Each show is one `<li class="show">`, in chronological order, with its lines in this order:

1. `show__date` — one `<time>` per showtime. The first carries the three-letter weekday and date (`Fri 15 January 2027, 7:00 pm`); a second showtime on the same date is just `9:00 pm`, joined by " and ".
2. `show__venue` — the venue name, or `Event Name @ Venue Name` when the show has a name of its own. It is an `<h2>` but is styled exactly like the address line; it gets no separate size, weight, or color.
3. `show__address` — `[STREET ADDRESS], [CITY]`.
4. The ticket link, directly under the address with no gap: a real booking URL, or the whole `<a>` deleted when tickets are optional or absent. Its `aria-label` is `Tickets for VENUE, DATE` and must name the same venue and date as the lines above.

## Procedure

1. Collect the facts from the user and the bookings calendar: show dates/times, venues, street addresses, ticket URLs, and event names. Missing anything → ask before editing. Confirm that calendar times are show times, not call times.
2. On shows, for each show duplicate an entire `<li class="show">`, in chronological order, and set the `<time>` text and matching `datetime` attribute, the venue line (applying the `@` rule), the address, and the ticket link. Deleting a show = deleting the whole list item, never leaving a stub.
3. For an empty calendar: delete every `<li class="show">` and remove the `hidden` attribute from the `.shows__empty` line, which stays exactly "No upcoming shows."
4. The about page's identity copy is fixed in `src/` and the root. Change it only when the user explicitly supplies new copy. For a shows-only site, leave `about.html` unpublished and delete the `<nav>` from `index.html` so the header holds only the wordmark.
5. `[YEAR]` in both footers: the current year.

## Verification

Every gate must pass before reporting done; all are one sweep on the deployed root (`src/` intentionally keeps the sample shows and their bracketed fields):

- **No leftover placeholders**: a content search for `\[[A-Z][A-Z ]+\]` over each published page returns nothing.
- **No sample dates left**: the template's five `datetime` values (`2027-01-15T19:00`, `2027-01-15T21:00`, `2027-01-23T20:30`, `2027-02-04T21:15`, `2027-02-17T19:30`) return nothing in the root. Any still present means an unfilled entry.
- **Structure intact**: each published page parses with no mismatches; `styles.css` braces balance; nav links resolve when a nav is present.
- **Order and styling**: shows read date → venue → address → tickets; `.show__venue` and `.show__address` share one rule block; the ticket link follows the address directly.
- **No new dependencies**: a content search for `http://`, `https://`, `<script`, and `@import` across the three files returns nothing except ticket booking URLs, and the Instagram profile link, in `href`.
- **Times are recomputed**, never carried from the template: every displayed weekday matches its `datetime`, and in a two-time entry both `datetime` values are correct.

## Pitfalls

- The visible text and the ticket `aria-label` drift apart easily — they must name the same venue and date.
- Field order is date → venue → address, tickets under the address. Do not restore the older address-first, venue-last order.
- The venue line is not a display heading: it shares the address's size, weight, and color. A separate smaller muted style is wrong.
- A two-time entry needs two `<time>` elements; the second carries only the time, and both must have the right `datetime`.
- The `<time>` element has two truths: displayed text and `datetime`. Both must say the same weekday and time.
- Weekdays are three letters with no period (`Sat`, `Tue`, `Thu`), not spelled out.
- SUMMARY in a calendar feed may be a show title, a venue nickname, or a combined "X at Y" label. Take the display name from the venue's own page when one is available, and split event from venue only when both are confirmed: "Old Maxwells" is a venue; "Hella510 at Fluid510" is an event and a venue.
- Calendar start times are often the performer's call times. Ask whether they are actual show times before publishing.
- The header nav is optional: shows-only deployments drop it. The template keeps it for two-page use.
- Past shows are not removed automatically; confirm with the user whether to prune, don't assume.
