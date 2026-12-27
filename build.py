"""Turn the CV note into one plain HTML file: build.py NOTE OUTPUT"""
import html
import re
import sys

PRIVATE = "## Not on the website"

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} - CV</title>
<meta name="description" content="CV of {name}, {role}">
<link rel="icon" href="data:,">
<style>
body {{ max-width: 44rem; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; font-family: serif; overflow-wrap: break-word }}
h2 {{ border-bottom: 1px solid; margin-top: 2rem }}
h3 {{ margin-bottom: 0 }}
h3 + p {{ margin-top: 0 }}
li {{ margin: .3rem 0 }}
h2, h3 {{ break-after: avoid }}
@media print {{ body {{ margin: 0; max-width: none; font-size: 10pt; line-height: 1.3 }} }}
</style>
</head>
<body>
<!--email_off--> <!-- stops Cloudflare from hiding the email behind a script -->
{body}
<!--/email_off-->
</body>
</html>
"""


def inline(text):
    text = html.escape(text, quote=True)
    text = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\(((?:https?://|mailto:)[^)\s]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)


def public_part(note):
    note = re.sub(r"\A---\n.*?\n---\n", "", note, flags=re.S)
    parts = re.split(rf"^{re.escape(PRIVATE)}[ \t]*$", note, maxsplit=1, flags=re.M)
    if len(parts) != 2:
        raise ValueError(f"the note has no '{PRIVATE}' heading, so private lines could leak")
    return re.sub(r"%%.*?%%", "", parts[0], flags=re.S)


def render(note):
    out, items, para, plain = [], [], [], []

    def flush():
        if items:
            out.append("<ul>\n" + "\n".join(f"<li>{inline(i)}</li>" for i in items) + "\n</ul>")
            items.clear()
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            plain.append(" ".join(para))
            para.clear()

    name = None
    for line in map(str.strip, public_part(note).splitlines()):
        heading = re.match(r"(#{1,4}) +(.+)", line)
        if heading:
            flush()
            level = len(heading[1])
            if level == 1:
                name = name or heading[2]
            out.append(f"<h{level}>{inline(heading[2])}</h{level}>")
        elif re.match(r"[-*] ", line):
            if para:
                flush()
            items.append(line[2:])
        elif not line:
            flush()
        elif items:
            items[-1] += " " + line
        else:
            para.append(line)
            if re.fullmatch(r"\*[^*]+\*", line):  # dates get their own line
                flush()
    flush()
    if not name or not plain:
        raise ValueError("the note needs a '# name' and a line under it")
    return PAGE.format(name=html.escape(name), role=html.escape(plain[0]), body="\n".join(out))


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        page = render(f.read())
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(page)
