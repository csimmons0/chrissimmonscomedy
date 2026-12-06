#!/usr/bin/env python3
r"""Render the IG-show-story image (claude.ai HTML template, PIL port).

Compares to the Chromium render in the skill it replaces: same canvas, same
padding (top 520, sides 88), same 54px Inter at line-height 89px, same
#3d3d3f on white; the only deltas are the font files ship beside this script
and the emoji is drawn from its 109px color-bitmap strike, resized to the
54px em.

Usage: python3 ig_story_render.py "story.json"  → writes the PNG named inside.
  story.json: {"png": "<output path>", "blocks": ["...", "..."], "emoji": "🎤"}
  Each block is the copy with lines separated by literal "\n".
"""

# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false, reportUnknownParameterType=false
import json
import pathlib
import sys
from typing import NotRequired, TypedDict

from PIL import Image, ImageDraw, ImageFont

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"
INK = (61, 61, 63)
SIZE = 54
LINE = 89
PAD_TOP, PAD_X = 520, 88
COL = 1080 - 2 * PAD_X
EMOJI_STRIKE = 109


class StorySpec(TypedDict):
    """The story.json the skill writes: output path, copy blocks, optional lead emoji."""

    png: str
    blocks: list[str]
    emoji: NotRequired[str]


def _line_advance(font: ImageFont.FreeTypeFont) -> float:
    """Places a block's first baseline inside its 89px CSS line box.

    Args:
        font: the text font, whose ascent and descent set the half-leading.

    Returns:
        The distance from the top of a line box to its baseline.
    """
    ascent, descent = font.getmetrics()
    half_leading = (LINE - (ascent + descent)) / 2
    return half_leading + ascent


def _emoji_tile(emoji_font: ImageFont.FreeTypeFont, emoji: str) -> Image.Image:
    """Draws the emoji from its color-bitmap strike, resized to the 54px em.

    Browsers scale the same bitmap strike when laying out the page. The canvas
    starts fully transparent, so getbbox() is the glyph's own extent, and a font
    that draws nothing leaves it None.

    Args:
        emoji_font: Noto Color Emoji at its one CBDT strike, 109px.
        emoji: the emoji to draw.

    Returns:
        The emoji cropped to its glyph and scaled to the text's em.

    Raises:
        SystemExit: the font drew nothing for the emoji.
    """
    tile = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((16, 16), emoji, font=emoji_font, embedded_color=True)
    box = tile.getbbox()
    if box is None:
        raise SystemExit(f"emoji {emoji!r} rendered nothing")
    tile = tile.crop(box)
    scale = SIZE / EMOJI_STRIKE
    size = (max(1, round(tile.width * scale)), max(1, round(tile.height * scale)))
    return tile.resize(size, Image.Resampling.LANCZOS)


def render(spec: StorySpec) -> None:
    """Renders the story image and writes it to the spec's PNG path.

    A line longer than the 904px column wraps at word boundaries, the safety net
    the browser had: the copy rules are meant to pre-break every line. Blocks
    sit one line apart, since the HTML template's 89px paragraph margin equals
    the line advance.

    Args:
        spec: the parsed story.json.

    Raises:
        SystemExit: the emoji drew nothing, or the text runs past the canvas.
    """
    text_font = ImageFont.truetype(str(ASSETS / "Inter-Latin-subset.ttf"), SIZE)
    emoji_font = ImageFont.truetype(
        str(ASSETS / "NotoColorEmoji-mic-subset.ttf"), EMOJI_STRIKE
    )

    img = Image.new("RGB", (1080, 1920), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    y = PAD_TOP
    for block_i, block in enumerate(spec["blocks"]):
        x = PAD_X
        baseline = y + _line_advance(text_font)
        emoji = spec.get("emoji")
        if block_i == 0 and emoji:
            tile = _emoji_tile(emoji_font, emoji)
            img.paste(tile, (PAD_X, round(baseline - tile.height + 8)), tile)
            x = PAD_X + SIZE + round(text_font.getlength(" "))
        for line in block.split("\\n") if "\\n" in block else block.split("\n"):
            cur = ""
            for word in line.split():
                trial = (cur + " " + word).strip()
                if text_font.getlength(trial) > COL and cur:
                    draw.text((x, baseline), cur, font=text_font, fill=INK, anchor="ls")
                    baseline += LINE
                    cur = word
                else:
                    cur = trial
            if cur:
                draw.text((x, baseline), cur, font=text_font, fill=INK, anchor="ls")
                baseline += LINE
        y = baseline
    out = pathlib.Path(spec["png"])
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    bottom = y - 1
    if bottom > 1920:
        raise SystemExit(f"text overflows the canvas (bottom {bottom})")
    print(f"wrote {out} ({1080}x{1920}), text spans y {PAD_TOP}..{bottom}")


if __name__ == "__main__":
    render(json.loads(pathlib.Path(sys.argv[1]).read_text()))
