"""Pillow horizontal single-line ink preflight; measurement is not a clipping guarantee."""
def contains(box, ink):
    return ink is not None and (box[0] <= ink[0] <= ink[2] <= box[2]
                           and box[1] <= ink[1] <= ink[3] <= box[3])


def measure(text, font, mode, anchor, xy, canvas_size):
    """Return advertised, explicit-mode and observed bounds on a scratch image.

    Coordinates use half-open pixel boxes. Refuse uncertain edge contact.
    Caller supplies a trusted FreeType font and sufficiently padded canvas.
    """
    from PIL import Image, ImageDraw
    if mode not in ('1', 'L') or anchor not in ('lt', 'ls', 'mm') or any(c in text for c in '\r\n'):
        raise ValueError('unsupported mode, anchor or multiline text')
    if not text or len(canvas_size) != 2 or not all(type(n) is int and 3 <= n <= 2048 for n in canvas_size):
        raise ValueError('empty text or out-of-scope canvas')
    im = Image.new('L', canvas_size)
    draw = ImageDraw.Draw(im)
    draw.fontmode = mode
    advertised = draw.textbbox(xy, text, font=font, anchor=anchor)
    native = font.getbbox(text, mode=mode, anchor=anchor)
    explicit = tuple(v + xy[i % 2] for i, v in enumerate(native))
    draw.text(xy, text, font=font, anchor=anchor, fill=255)
    from text_ink_receipt import scan
    ink = scan(im.tobytes(), *im.size)
    safe_area = (1, 1, canvas_size[0]-1, canvas_size[1]-1)
    if ink is None or not contains(safe_area, ink) or not contains(safe_area, explicit):
        raise ValueError('empty ink or insufficient scratch padding')
    return dict(advertised=advertised, explicit=explicit, actual=ink,
                advertised_contains=contains(advertised, ink),
                explicit_contains=contains(explicit, ink))


def replay():
    from PIL import ImageFont, __version__
    rows = []
    for size in (10, 15, 22):
        for text in ('Hello, world', 'AVATAR 404', 'iii WWW', '2027 / 01', 'gypqj', 'A B C'):
            for mode in ('1', 'L'):
                for anchor in ('lt', 'ls', 'mm'):
                    result = measure(text, ImageFont.load_default(size=size), mode, anchor, (120,50), (320,100))
                    rows.append(dict(size=size,text=text,mode=mode,anchor=anchor,**result))
    return dict(version=__version__, rows=rows)


if __name__ == '__main__':
    import json
    print(json.dumps(replay(), indent=2))
