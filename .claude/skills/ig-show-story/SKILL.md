---
name: "ig-show-story"
description: "Render Chris's plain-text Instagram story PNG announcing upcoming comedy shows (mic-emoji headline) from the deployed comedy website's show list or show details he gives."
---

# Instagram show-announcement story

Chris posts a plain white, text-only 1080×1920 image to his Instagram story listing where he's performing. This skill produces that PNG. It runs in this repo's session (chrissimmonscomedy), and is for upcoming-show announcements (one show or a multi-week batch), not cancellation notices or other updates.

## 1. Gather the shows

Primary source: the deployed root `index.html` of this repo — `populate-comedy-website`
keeps it current from the bookings calendar, so it is the canonical show list. Never
read shows from `src/index.html`: those are format-modeling samples only.

- Read each `<li class="show">`: the `<time>` text and its `datetime`, `show__venue`,
  and `show__address`. Ticket links don't go on the story.
- Window: shows within two weeks from the present. Chris adjusts it per session
  ("this week", "drop tonight's show") — follow whatever he says over this default.
- If the site is stale or he names shows not on it, fall back to links he gives or
  the known-venue facts below; ask only if a date or time can't be determined.
- Known venues (story shows street + city, no state/ZIP):
  - Tommy T's Comedy Club: 5104 Hopyard Rd, Pleasanton. Open mic: sign-ups 7pm,
    starts 7:30pm. Wing Wednesday is their 8pm Wednesday show.
  - Hella510 (HellaFunny pop-up) is at Fluid510: 1544 Broadway, Oakland.
    Fridays and Saturdays, 7pm & 9pm.
  - Sports Page: 10440 MacArthur Blvd, Oakland.
  - Old Maxwells: 341 13th St, Oakland.

## 2. Write the copy

Map site facts to story style (the two deliberately differ):

- Date and time: the site's `Fri 15 January 2027, 7:00 pm` (datetime
  `2027-01-15T19:00`) is `Fri 1/15, 7pm` on the story — `D M/D` with no leading
  zeros and bare `7pm`/`8:30pm` times. A second showtime on the same date is
  joined by " and " on the site but " & " on the story: `Sat 12/5, 7pm & 9pm`.
  Derive the weekday from the `datetime`, not the site text.
- Venue: the site's `Hella510 @ Fluid510` becomes `Hella510 at Fluid510`; a venue
  with no show name is just the venue, `Tommy T’s`.
- Address passes through as-is (street, city).

Conventions (don't restyle):

- Headline, all caps, mic emoji first, ending in a colon. Default `🎤 UPCOMING SHOWS:`;
  for a single show `🎤 CATCH ME AT <VENUE/SHOW> THIS <DAY>, M/D` also works. Change the
  wording only when Chris asks, and keep the mic emoji.
- One block per show, three lines:
  1. `Wed 10/14, 8pm` (two times: `Sat 10/17, 7pm & 9pm`)
  2. `<Show name> at <Venue>` — or just the venue when there's no show name
  3. `<Street>, <City>`
- Shows in chronological order. Sentence case in the blocks, caps only in the
  headline. Curly apostrophe (’) in names like Tommy T’s.
- Keep each line short enough to fit one line in the 904px-wide text column at
  54px (roughly 28 characters of caps, 32 of mixed case). Break long lines
  yourself with `\n` in the block rather than letting the renderer wrap; if the
  renderer reports a wrapped line, say so and shorten the copy.

## 3. Render

Run the script that ships with this skill, from this repo's root:

```
python3 .claude/skills/ig-show-story/scripts/ig_story_render.py <spec.json>
```

Write the spec under the session's scratch dir:

```json
{
  "png": "/home/chris/exports/this-week-shows-12-10.png",
  "emoji": "🎤",
  "blocks": [
    "UPCOMING SHOWS:",
    "Tue 12/8, 8pm\nSports Page\n10440 MacArthur Blvd, Oakland",
    "Thu 12/10, 8pm\nOld Maxwells\n341 13th St, Oakland"
  ]
}
```

The PNG goes under `~/exports/` (`mkdir -p` first if it's missing), named after
the shows, e.g. `this-week-shows-12-10.png`.

The Inter and mic-emoji subsets in the skill's `assets/` reproduce the original
typography — Inter Regular 54px, line-height 89px, #3d3d3f on white, body
padding 520px top and 88px sides — and the emoji is drawn from Noto Color
Emoji's 109px bitmap strike, resized to the 54px em. Don't restyle; only the
copy changes. The script prints the exact text span and fails loudly if content
overflows the canvas; if more than about three shows push the text near the
bottom, say so and suggest trimming the venue lines rather than shrinking type.

## 4. Deliver

Reply with the PNG's absolute path and one or two lines: the headline, plus any
assumption (a show excluded from the window, a date taken from a listing rather
than Chris). Nothing in chat previews an image — say Chris pulls the file from
that path directly.

On follow-up edits ("change X to Y", "drop the 12/5 shows"), edit only the
`blocks` in the spec, re-render, and reply with the same path again. Keep the
mic emoji at the start of the headline unless told otherwise.
