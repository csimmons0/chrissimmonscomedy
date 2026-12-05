---
name: populate-comedy-website
description: Populates the personal comedy website template (website/) — adding or updating shows, the bio, and identity fields. Use whenever the user gives show dates, venue bookings, bio text, or contact changes for their comedy site.
---

# Populating the comedy website

A two-page static site with no JavaScript and no remote assets: `website/index.html` (Upcoming Shows), `website/about.html` (bio), `website/styles.css` (shared), `website/images/headshot.jpg`. This skill fills the bracketed `[PLACEHOLDER]` fields with real facts and keeps the design untouched. It is a fill-in skill, not a redesign skill.

## Ground rules

1. **The site is plain on purpose.** Copy states facts in complete, quiet sentences. No jokes, no wordplay, no asides, no cleverness — Chris had all of these removed deliberately. Restraint is the aesthetic.
2. **Never invent facts.** Names, dates, venues, addresses, ticket URLs, and bio sentences come from the user. A missing detail is a question to ask, not a blank to fill.
3. **`styles.css` and the image are not part of this skill.** Do not edit them, add fonts, add scripts, or "improve" spacing. Class names are shared by both pages; renaming anything in the HTML breaks the other page's layout.

## Placeholder map

| Token | Meaning |
| --- | --- |
| `[COMEDIAN NAME]` | Stage name — `<title>`, meta description, wordmark, bio lede, footers |
| `[CITY]` | Home city (California is assumed everywhere else; addresses carry no state) — wordmark role, per-show address line, bio lede |
| `[YEAR]` | Copyright year, both footers |
| `[VENUE NAME]` | Venue, one per show — `index.html` only |
| `[STREET ADDRESS]` | Venue street address, one per show — `index.html` only |
| `[DATE]` | Ticket `aria-label` only; goes with the real date once set |
| `[CONTACT EMAIL]` | Booking email — `about.html` only |
| `[BIO PARAGRAPH]` | The self-description — `about.html` only |

Sample dates in the template (January–February 2027) model the format only. Populated shows carry the user's real dates.

## Procedure

1. Collect the facts from the user: show dates/times, venues, street addresses, ticket URLs, bio text, email. Missing anything → ask before editing.
2. On shows, for each show duplicate an entire `<li class="show">` (`website/index.html`), in chronological order, and set, within the item: the `<time>` text and its `datetime` attribute — weekday spelled out, `Friday 15 January 2027, 7:00 pm`; the `[STREET ADDRESS], [CITY]` line; `[VENUE NAME]`; the ticket `href` (real booking URL, or delete the whole `<a>` if none); and the ticket `aria-label`, `"Tickets for {venue}, {date}"`. Deleting a show = deleting the whole list item, never leaving a stub.
3. For an empty calendar: delete every `<li class="show">` and remove the `hidden` attribute from the `.shows__empty` line, which stays exactly "No upcoming shows."
4. On the about page, replace `[COMEDIAN NAME]`, `[CITY]`, `[CONTACT EMAIL]`, and `[BIO PARAGRAPH]` with the user's text in each place they occur, including `<title>`, the meta description, and the wordmark. The bio paragraph is written in the user's voice from what they said, plain factual sentences; if the user gives the text verbatim, use it verbatim.
5. `[YEAR]` in both footers: the current year.

## Verification

Every gate must pass before reporting done; all four are one sweep:

- **No leftover placeholders**: `search_files(target='content', pattern='\\[[A-Z][A-Z ]+\\]', path=<site dir>)` returns nothing.
- **No sample dates left**: a content search for the template's four `datetime` values (`2027-01-15T19:00`, `2027-01-23T20:30`, `2027-02-04T21:15`, `2027-02-17T19:30`) returns nothing once the user's shows are in. Any still present means an unfilled entry.
- **Structure intact**: both pages parse with no mismatches (a quick `html.parser` stack check via `execute_code`); `styles.css` braces balance; nav links resolve between `index.html` and `about.html`.
- **No new dependencies**: a content search for `http://`, `https://`, `<script`, and `@import` across the three files returns nothing (ticket booking URLs in `href` are the one expected exception to a bare `http` grep — they are content, not dependencies).

## Pitfalls

- The visible text and the ticket `aria-label` drift apart easily — they must name the same venue and date.
- The `<time>` element has two truths: displayed text and `datetime`. Both must say the same weekday and time; the site spells out weekdays, so the `datetime` must actually fall on the displayed one.
- Field order inside a show is date → address → venue, with the venue deliberately the smallest line. Do not "restore" venue-first ordering.
- Past shows are not removed automatically; confirm with the user whether to prune, don't assume.
