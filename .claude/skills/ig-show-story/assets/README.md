OFL 3.0 (SIL Open Font License) — both fonts are OFL-licensed and safe to keep with the tree:

- Inter-Latin-subset.ttf — Inter (Rasmus Andersson / Google Fonts), the
  variable font from google/fonts `ofl/inter`, subset with pyftsubset to
  Basic Latin (U+0020-007E), the curly apostrophe (U+2019), and the middle dot
  (U+00B7). Default instance (Regular 400) is what the renderer uses.
- NotoColorEmoji-mic-subset.ttf — Noto Color Emoji (Google), the CBDT
  bitmap build from Ubuntu's `fonts-noto-color-emoji` package, subset to the
  microphone U+1F3A4. Pillow renders its single 109px strike; the renderer
  resizes it to the 54px em, which is what a browser does with the same
  bitmap when the claude.ai original rendered the story in Chromium.

Subsetting is regeneration, not design: to refresh, re-download the source
font and re-run pyftsubset with the same unicodes. Do not hand-edit.
