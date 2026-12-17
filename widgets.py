"""Small reusable UI pieces for THE LAST CONVOY: the Button class, a bar, text drawing and text helpers.

Text is never scaled and never changes size to fit (pick_font gives the role's font), wrap by pixel width (wrap_pixels), and shorten
with "..." (fit_text, ellipsize) so that no string runs outside its rectangle. Rendered text surfaces are kept in
a small bounded cache (text_surface), so the same string is not rendered again every frame.
"""
import pygame

from history_log import Marked
from layout_sizes import element_size, label_pad
from theme import (ACCESS, ANTIALIAS, BLUE, BORDER, DARK, DISABLED_BG, DISABLED_TEXT, FONT, GREEN, PANEL_LIGHT, RED, WHITE,
                   YELLOW, pixel_font)

# ---- Pixel-art building blocks -----------------------------------------------------------------------------------
PIX = 2   # one "pixel" of the UI frame in screen pixels: outlines, bevels and corner steps are whole multiples of it


def _lighter(color):
    return tuple(int(c + (255 - c) * 0.22) for c in tuple(color)[:3])


def _darker(color):
    return tuple(int(c * 0.6) for c in tuple(color)[:3])


def draw_panel(surface, rect, fill, raised=0, outline=None):
    """A pixel-art panel: hard edges, a one-step cut at each corner, a dark outline and a bevel (a light edge top and
    left and a dark one bottom and right). raised=1 looks like a button standing out, -1 like one pressed in or a
    sunken field, 0 is flat. The outline is the border colour in high contrast, else a dark colour."""
    rect = pygame.Rect(rect)
    if rect.w < 1 or rect.h < 1:
        return
    p = PIX
    outline = outline if outline is not None else (BORDER if ACCESS["high_contrast"] else DARK)
    if rect.w < 6 * p or rect.h < 6 * p:   # too small for the stepped corners
        pygame.draw.rect(surface, fill, rect)
        pygame.draw.rect(surface, outline, rect, 1)
        return
    x, y, w, h = rect
    pygame.draw.rect(surface, outline, (x + p, y, w - 2 * p, h))
    pygame.draw.rect(surface, outline, (x, y + p, w, h - 2 * p))
    ix, iy, iw, ih = x + p, y + p, w - 2 * p, h - 2 * p
    pygame.draw.rect(surface, fill, (ix + p, iy, iw - 2 * p, ih))
    pygame.draw.rect(surface, fill, (ix, iy + p, iw, ih - 2 * p))
    if raised:
        light, dark = (_lighter(fill), _darker(fill)) if raised > 0 else (_darker(fill), _lighter(fill))
        pygame.draw.rect(surface, light, (ix + p, iy, iw - 2 * p, p))
        pygame.draw.rect(surface, light, (ix, iy + p, p, ih - 2 * p))
        pygame.draw.rect(surface, dark, (ix + p, iy + ih - p, iw - 2 * p, p))
        pygame.draw.rect(surface, dark, (ix + iw - p, iy + p, p, ih - 2 * p))


def draw_frame(surface, rect, color, thickness=2 * PIX):
    """Only a pixel-art frame (the same stepped corners as draw_panel), drawn over what is there: the keyboard focus
    ring and selection rings."""
    rect = pygame.Rect(rect)
    p, t = PIX, max(1, thickness)
    if rect.w < 4 * p or rect.h < 4 * p:
        pygame.draw.rect(surface, color, rect, min(t, 2))
        return
    x, y, w, h = rect
    pygame.draw.rect(surface, color, (x + p, y, w - 2 * p, t))
    pygame.draw.rect(surface, color, (x + p, y + h - t, w - 2 * p, t))
    pygame.draw.rect(surface, color, (x, y + p, t, h - 2 * p))
    pygame.draw.rect(surface, color, (x + w - t, y + p, t, h - 2 * p))


def clamp(value, low, high):
    return max(low, min(high, value))


def fit_text(text, font, max_width):
    """`text`, cut short with "..." when it is wider than max_width pixels in `font`."""
    text = str(text)
    if font.size(text)[0] <= max_width:
        return text
    while text and font.size(text + "...")[0] > max_width:
        text = text[:-1]
    return text.rstrip() + "..." if text else ""


def ellipsize(text, font, max_width):
    """`text` with "..." added, cut so that the whole fits `max_width` (marks text that was left out)."""
    text = str(text)
    while text and font.size(text + "...")[0] > max_width:
        text = text[:-1]
    return text.rstrip() + "..."


def fit_variants(font, width, variants):
    """The first of `variants` (longest first) that fits `width` in `font`; the last one (cut by fit_text) if none."""
    for variant in variants:
        if font.size(variant)[0] <= width:
            return variant
    return variants[-1]


def pick_font(fonts, strings, max_width, max_height=None):
    """The font for this text: the first of `fonts` (the role's own size for the current setting). It never moves to a
    smaller one because the text is long or the box is small: the caller cuts a string that is too wide with "..." (fit_text).
    The arguments after `fonts` are accepted so that existing callers keep working, and are ignored."""
    return fonts[0]


def wrap_pixels(string, font, max_width):
    """Split text into lines that fit `max_width` pixels in `font` (a single word wider than that is kept whole;
    draw such lines through fit_text)."""
    lines, current = [], ""
    for word in str(string).split():
        trial = (current + " " + word).strip()
        if current and font.size(trial)[0] > max_width:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


def fit_paragraph(string, fonts, width, height, line_gap=2):
    """(font, lines) for wrapped text in a `width` x `height` box, in the first of `fonts`. The size never shrinks to fit: if
    the text is too tall, its lines are cut to what fits and the last visible line ends in "..." so the cut is visible."""
    font = fonts[0]
    lines = wrap_pixels(string, font, width)
    room = max(1, height // (font.get_linesize() + line_gap))
    if len(lines) > room:
        lines = lines[:room]
        lines[-1] = ellipsize(lines[-1], font, width)
    return font, lines


# ---- Cached text surfaces ----------------------------------------------------------------------------------------
_TEXT_CACHE = {}
_TEXT_CACHE_LIMIT = 768   # the least recently used surfaces are dropped, so the cache stays small


def text_surface(text, font, color=WHITE):
    """The rendered `text` in `font` and `color`, from a bounded cache keyed by (font, string, colour).

    The returned surface is shared: blit it, never draw on it.
    """
    key = (font, str(text), tuple(color))
    surface = _TEXT_CACHE.pop(key, None)
    if surface is None:
        surface = font.render(key[1], ANTIALIAS, color)   # un-smoothed in the pixel-art look (theme.PIXEL_TEXT)
    _TEXT_CACHE[key] = surface   # (re)inserted last, so the oldest entries come first
    while len(_TEXT_CACHE) > _TEXT_CACHE_LIMIT:
        del _TEXT_CACHE[next(iter(_TEXT_CACHE))]
    return surface


_DIM_CACHE = {}


def draw_dim(surface, alpha=205):
    """Darken the whole surface (behind a popup). The translucent layer is cached per size and alpha, so nothing is
    allocated every frame."""
    key = (surface.get_size(), alpha)
    shade = _DIM_CACHE.get(key)
    if shade is None:
        shade = pygame.Surface(key[0], pygame.SRCALPHA)
        shade.fill((0, 0, 0, alpha))
        if len(_DIM_CACHE) > 4:
            _DIM_CACHE.clear()
        _DIM_CACHE[key] = shade
    surface.blit(shade, (0, 0))


def draw_text(surface, text, x, y, color=WHITE, font=FONT):
    surface.blit(text_surface(text, font, color), (x, y))


def colored_parts(text, base):
    """[(piece, colour)] for one message: the parts its `marks` call good are GREEN, the bad ones RED (history_log.Marked;
    the rules set them when the message is written), the rest `base`. A plain str has no marks and is all `base`. (GREEN / RED
    are theme colours, so the colour-blind palette recolours them too.)"""
    parts, last = [], 0
    for start, end, tone in sorted(getattr(text, "marks", ())):
        if start < last:
            continue
        if start > last:
            parts.append((str(text)[last:start], base))
        parts.append((str(text)[start:end], GREEN if tone == "good" else RED))
        last = end
    if last < len(text):
        parts.append((str(text)[last:], base))
    return parts or [("", base)]


def fit_marked(text, font, max_width):
    """fit_text that keeps the good / bad marks of a Marked message (cut at the end, so the marks only get clipped)."""
    cut = fit_text(text, font, max_width)
    if cut == text:
        return text
    keep = len(cut) - 3 if cut.endswith("...") else len(cut)
    return Marked(cut, [(a, min(b, keep), tone) for a, b, tone in getattr(text, "marks", ()) if a < keep])


def draw_spans(surface, spans, x, y, base, font):
    """Draw [(piece, colour)] one after the other from (x, y); a colour of None means `base`."""
    for piece, color in spans:
        if piece:
            draw_text(surface, piece, x, y, base if color is None else color, font)
            x += font.size(piece)[0]


def draw_colored_text(surface, text, x, y, base, font):
    """Draw one line of text with its good / bad parts coloured (see colored_parts); the rest of
    the line is `base`. For text that is wrapped over several lines use wrap_colored + draw_spans instead, so a name on one
    line and its number on the next keep their colour."""
    draw_spans(surface, colored_parts(text, None), x, y, base, font)


def wrap_colored(text, font, max_width):
    """[(line, spans)]: `text` wrapped like wrap_pixels, each line with its coloured pieces [(piece, colour)] (colour None =
    the caller's base colour). The colours are worked out on the WHOLE text first and then cut into lines, so "Horde gap"
    at the end of one line and "-4 km" at the start of the next are both still red."""
    if not isinstance(text, str):
        text = str(text)
    marks = []   # the colour of every character of `text`
    for piece, color in colored_parts(text, None):
        marks.extend([color] * len(piece))
    out, pos = [], 0
    for line in wrap_pixels(text, font, max_width):
        chars = []   # (character, colour) of this line
        for word in line.split():
            start = text.index(word, pos)
            if chars:
                before, after = chars[-1][1], marks[start]
                chars.append((" ", before if before == after else None))   # a space between two same-coloured words stays coloured
            chars.extend(zip(word, marks[start:start + len(word)]))
            pos = start + len(word)
        spans = []
        for char, color in chars:
            if spans and spans[-1][1] == color:
                spans[-1] = (spans[-1][0] + char, color)
            else:
                spans.append((char, color))
        out.append((line, spans))
    return out


def skip_spans(spans, count):
    """`spans` without their first `count` characters and without leading spaces (to drop a label drawn separately)."""
    out = []
    for piece, color in spans:
        if count >= len(piece):
            count -= len(piece)
            continue
        piece, count = piece[count:], 0
        if not out:
            piece = piece.lstrip()
        if piece:
            out.append((piece, color))
    return out


def text_in_rect(surface, string, rect, color, font, align="left"):
    """Draw one line of text vertically centred in `rect`, cut short with "..." so that it stays inside it."""
    x, y, w, h = rect
    image = text_surface(fit_text(string, font, w), font, color)
    ty = y + (h - image.get_height()) // 2
    if align == "right":
        surface.blit(image, (x + w - image.get_width(), ty))
    elif align == "center":
        surface.blit(image, (x + (w - image.get_width()) // 2, ty))
    else:
        surface.blit(image, (x, ty))


def element_font(name):
    """The font of text element `name` (see layout_sizes.py) with the current text-size setting."""
    return pixel_font(element_size(name))


def draw_heading(surface, string, rect, color=WHITE, fonts=None, align="left", element="heading"):
    """A heading in the heading font of the text-size setting (24 px at Normal). The size never changes to fit the rectangle:
    a title that is too wide is cut with "...". `element` is the name in layout_sizes.py (default "heading"). `fonts` is accepted
    so that existing callers keep working, and is ignored."""
    font = element_font(element)
    text_in_rect(surface, string, rect, color, font, align)


def draw_lines(surface, lines, rect, font, color=WHITE, align="left", line_gap=2):
    """Draw `lines` one under the other from the top of `rect`; each is cut with fit_text to the rect's width.
    Returns the y below the last line."""
    x, y, w, _h = rect
    step = font.get_linesize() + line_gap
    for line in lines:
        text_in_rect(surface, line, (x, y, w, step), color, font, align)
        y += step
    return y


def _bar_frame(surface, x, y, width, height):
    """The frame and dark well of a pixel-art bar; returns the inside rectangle (x, y, w, h) the fill goes in."""
    t = PIX if height >= 8 and width >= 8 else 1
    pygame.draw.rect(surface, BORDER, (x, y, width, height))
    inner = (x + t, y + t, max(0, width - 2 * t), max(0, height - 2 * t))
    pygame.draw.rect(surface, DARK, inner)
    return inner


def _bar_block(surface, x, y, width, height, color):
    """One filled stretch of a bar: the colour with a light stripe on top and a dark one at the bottom (pixel shading)."""
    pygame.draw.rect(surface, color, (x, y, width, height))
    if height >= 6:
        pygame.draw.rect(surface, _lighter(color), (x, y, width, PIX))
        pygame.draw.rect(surface, _darker(color), (x, y + height - PIX, width, PIX))


def draw_bar(surface, x, y, width, height, value, maximum, color):
    """A pixel-art bar: a framed dark well filled in steps of whole UI pixels (so the end of the fill moves in chunks)."""
    ix, iy, iw, ih = _bar_frame(surface, x, y, width, height)
    share = clamp(value / max(1, maximum), 0, 1)
    fill = int(iw * share)
    if share > 0:
        fill = max(PIX, fill // PIX * PIX) if iw >= PIX else fill
        fill = min(fill, iw)
    if fill > 0 and ih > 0:
        _bar_block(surface, ix, iy, fill, ih, color)


def draw_segmented_bar(surface, x, y, width, height, segments, maximum):
    """One bar shared by several things that add up to `maximum` (for example food + water + scrap against the cargo
    capacity). `segments` is [(value, colour), ...] from left to right; whatever is left of the bar is free space.
    Each part is at least one pixel wide when it is not zero, and a thin dark line separates neighbouring parts, so
    the parts can be told apart by position and not only by colour."""
    ix, iy, iw, ih = _bar_frame(surface, x, y, width, height)
    shown = [(value, color) for value, color in segments if value > 0]
    total = max(1, maximum)
    used = 0
    edge_before = 0
    for index, (value, color) in enumerate(shown):
        used += value
        edge = int(iw * clamp(used / total, 0, 1) + 0.5)
        edge = min(iw, max(edge, edge_before + 1))
        if edge > edge_before and ih > 0:
            _bar_block(surface, ix + edge_before, iy, edge - edge_before, ih, color)
            if index and edge - edge_before >= 3:
                pygame.draw.rect(surface, DARK, (ix + edge_before, iy, 1, ih))   # the line between two parts
        edge_before = edge


class Button:
    def __init__(self, rect, label, action, enabled=True, font=None):
        self.font = font   # None: chosen when drawn (_auto_font); a popup sets one font for all its buttons
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action
        self.enabled = enabled
        self.focused = False   # set by keys.KeyNav each frame: the button the keyboard is on
        self.icon = None   # optional: a function side -> Surface (or None) for a small square picture drawn at the button's left edge

    def draw(self, surface, selected=False):
        if not self.enabled:
            color, text_color, raised = DISABLED_BG, DISABLED_TEXT, 0
        else:
            color, text_color = (BLUE if selected else PANEL_LIGHT), WHITE
            raised = -1 if selected else 1   # a selected / toggled-on button looks pressed in
        draw_panel(surface, self.rect, color, raised)
        sink = PIX if raised < 0 else 0   # the label and the icon sink with the button
        left = 0   # the width the icon takes from the left edge; the label is centred in what is left
        if self.icon is not None:
            pad = max(2 * PIX, self.rect.h // 8)
            side = self.rect.h - 2 * pad
            image = self.icon(side) if side >= 8 else None
            if image is not None:
                surface.blit(image, (self.rect.x + pad, self.rect.y + pad + sink))
                left = side + 2 * pad
        # The label never changes size: one that does not fit the button is cut short with "..." (or to nothing), so layouts
        # must make a button at least label_width(chars) wide.
        room = max(1, self.rect.w - left - label_pad())
        font = self.font if self.font is not None else self._auto_font(surface.get_size(), room)
        label = text_surface(fit_text(self.label, font, room), font, text_color)
        centre = (self.rect.x + left + (self.rect.w - left) // 2, self.rect.centery + sink)
        surface.blit(label, label.get_rect(center=centre))
        if self.focused and self.enabled:
            draw_frame(surface, self.rect, YELLOW)   # keyboard focus ring

    def _auto_font(self, window, room):
        """The body font of the text-size setting (16 px at Normal), the same for every button: it does not depend on the
        label, the button's size or the window (`room` is accepted and ignored). A label that is too wide is cut with "..." """
        return element_font("button")

    def clicked(self, pos):
        return self.enabled and self.rect.collidepoint(pos)
