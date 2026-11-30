import pathlib

base = pathlib.Path("site_v2/sonnet/_work/phosphor")
names = ["clipboard-text", "images", "calculator", "seal-check"]

for name in names:
    src = base / f"{name}-duotone.svg"
    text = src.read_text(encoding="utf-8")
    text = text.replace(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" fill="currentColor">',
        '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 256 256" fill="#14213D">',
    )
    text = text.replace('opacity="0.2"', 'fill="#FCA311" opacity="0.55"')
    out = base / f"{name}-kv.svg"
    out.write_text(text, encoding="utf-8")
    print(out, len(text))
