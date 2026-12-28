"""Makes the four files in online/ from cv.tex:

cv.pdf      the page it makes
cv.svg      the same page as a picture, for my site
cv.png      the same picture, for the README
cv-data.js  for showing how the source becomes the page: the source, how far down the page each of its lines reaches
            (0 to 1) and the CV as HTML

Run it with: python3 make.py
It needs pdflatex and poppler. When something is wrong it stops and leaves online/ as it was.
"""
import gzip
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CV = Path(__file__).resolve().parent / 'cv.tex'
ONLINE = CV.parent / 'online'

# No date and no id in the PDF, so the same source makes the same file with the same LaTeX.
LATEX = r'\pdfinfoomitdate=1 \pdftrailerid{}\input{cv}'


def stop(problem):
    sys.exit(f'Stopped, the old CV stays. {problem}')


def run(folder, *command):
    done = subprocess.run(command, cwd=folder, capture_output=True, encoding='utf-8', errors='replace')
    if done.returncode:
        stop(f'{command[0]} failed:\n{done.stdout[-500:]}{done.stderr}')
    return done.stdout


# --- How far down the page each line reaches ---


def line_depths(synctex, count):
    lowest = {}
    # "1," is the first file LaTeX opened: cv.tex. The place is in 1/65536 of a TeX point.
    for line, y in re.findall(r'^[xkg$]1,(\d+):-?\d+,(\d+)', synctex, re.M):
        lowest[int(line)] = max(lowest.get(int(line), 0), int(y) / 65536 / 72.27 * 72)
    depths, depth = [], 0
    for line in range(1, count + 1):
        if line in lowest:
            # 4 points more for what hangs below the line of text. An A4 page is 842 points high.
            depth = max(depth, (lowest[line] + 4) / 842)
        depths.append(round(min(depth, 1), 4))
    return depths


# --- The CV as HTML ---
# This knows only the commands my CV uses and stops at any other. The ones I define in cv.tex itself (\role) are read
# from there.

NO_TEXT = {'noindent', 'selectfont', 'small'}
NO_TEXT_WITH_VALUES = {'vspace': 1, 'color': 1, 'fontsize': 2}  # how many {values} follow
NEW_PARAGRAPH = {'par', 'smallskip'}
SYMBOLS = {'textperiodcentered': '·', 'textendash': '–'}
STYLES = {'bfseries': 'b', 'itshape': 'i'}  # these hold until the end of the group
CHARACTERS = {'\n': ' ', '~': ' ', "'": '’', '--': '–', '---': '—'}

TOKEN = re.compile(r'\\(?P<command>[A-Za-z]+\*?) *|\\(?P<escaped>.)|(?P<gap>\n\s*\n)|---?|.', re.S)
PARAGRAPH = '\0'


def group(tex, start, left='{', right='}'):
    """What is between the brackets that open at start, and the place after them."""
    while tex[start].isspace():
        start += 1
    depth = 0
    for i in range(start, len(tex)):
        if tex[i] in left + right and tex[i - 1] != '\\':
            depth += 1 if tex[i] == left else -1
        if depth == 0:
            break
    if tex[start] != left or depth:
        stop(f'make.py expected {left}...{right} here: {tex[start:start + 60]!r}')
    return tex[start + 1:i], i + 1


def to_html(tex, macros):
    out, close, i = '', '', 0

    def value():
        nonlocal i
        inside, i = group(tex, i)
        return inside

    def read(part):
        return to_html(part, macros)

    def read_item(part):
        return read(part).replace(PARAGRAPH, ' ').strip()

    while i < len(tex):
        if tex[i] == '{':
            out += read(value())
            continue
        token = TOKEN.match(tex, i)
        i = token.end()
        command = token['command']
        if token['gap'] or command in NEW_PARAGRAPH:
            out += PARAGRAPH
        elif token['escaped']:
            if token['escaped'] not in ' &%$#_':
                stop(f'Teach make.py the command {token[0]}')
            out += html.escape(token['escaped'])
        elif not command:
            out += CHARACTERS.get(token[0]) or html.escape(token[0], quote=False)
        elif command in macros:
            count, text = macros[command]
            for number in range(1, count + 1):
                text = text.replace(f'#{number}', value())
            out += read(text)
        elif command in NO_TEXT:
            pass
        elif command in NO_TEXT_WITH_VALUES:
            for _ in range(NO_TEXT_WITH_VALUES[command]):
                value()
        elif command in SYMBOLS:
            out += SYMBOLS[command]
        elif command == 'hfill':
            out += '<br>'
        elif command in STYLES:
            out += f'<{STYLES[command]}>'
            close = f'</{STYLES[command]}>' + close
        elif command == 'textbf':
            out += f'<b>{read(value())}</b>'
        elif command == 'href':
            address = re.sub(r'\\([&%#_])', r'\1', value())
            if '\\' in address:
                stop(f'make.py cannot read this address: {address}')
            name = read(value())
            # In the PDF my name links to my site. On the site itself that link would count as a visit from the PDF.
            out += name if 'utm_source=cv' in address else f'<a href="{html.escape(address)}">{name}</a>'
        elif command == 'section*':
            out += f'{PARAGRAPH}<h3>{read(value())}</h3>{PARAGRAPH}'
        elif command == 'begin':
            name = value()
            end = f'\\end{{{name}}}'
            inside, _, rest = tex[i:].partition(end)
            i = len(tex) - len(rest)
            if inside.startswith('['):
                inside = inside[group(inside, 0, '[', ']')[1]:]
            items = re.split(r'\\item\b', inside)[1:]
            if name == 'center':
                out += PARAGRAPH + read(inside) + PARAGRAPH
            elif name == 'itemize':
                listed = ''.join(f'<li>{read_item(item)}</li>' for item in items)
                out += f'{PARAGRAPH}<ul>{listed}</ul>{PARAGRAPH}'
            elif name == 'description':
                for item in items:
                    label, after = group(item, 0, '[', ']')
                    out += f'{PARAGRAPH}<b>{read(label)}</b> {read_item(item[after:])}{PARAGRAPH}'
            else:
                stop(f'Teach make.py the environment {name}')
        else:
            stop(f'Teach make.py the command \\{command}')
    return out + close


def cv_as_html(source):
    # A % that is not written as \% hides the rest of its line. The PDF misses it too, so comparing them does not show it.
    percent = re.search(r'^(?:\\.|[^%\\\n])*\d[ ~]?%', source, re.M)
    if percent:
        stop(f'Write \\% for the percent sign here: {percent[0][-60:]}')
    # Comments. One at the end of a paragraph leaves the empty line after it.
    source = re.sub(r'(?<!\\)%.*(?=\n[ \t]*\n)', '', source)
    source = re.sub(r'(?<!\\)%.*\n[ \t]*', '', source)
    before, body = source.split(r'\begin{document}')
    macros = {}
    for found in re.finditer(r'\\newcommand\{\\(\w+)\}(?:\[(\d)\])?', before):
        macros[found[1]] = int(found[2] or 0), group(before, found.end())[0]
    blocks = []
    for block in to_html(body.split(r'\end{document}')[0], macros).split(PARAGRAPH):
        block = re.sub(r'\s*<br>\s*', '<br>', re.sub(r'\s+', ' ', block)).strip()
        if block:
            blocks.append(block if block.startswith(('<h3>', '<ul>')) else f'<p>{block}</p>')
    return '\n'.join(blocks)


def check_same_words(text, pdf_text):
    ours = html.unescape(re.sub(r'</?(b|i|a)\b[^>]*>', '', text))
    ours = re.sub(r'<[^>]+>', ' ', ours).split()
    theirs = pdf_text.replace('•', ' ').split()
    if ours != theirs:
        first = next((i for i, (a, b) in enumerate(zip(ours, theirs)) if a != b), min(len(ours), len(theirs)))
        place = slice(max(first - 3, 0), first + 4)
        stop('The HTML and the PDF do not have the same words.\n'
             f'HTML: {" ".join(ours[place])}\nPDF:  {" ".join(theirs[place])}')


# --- The picture with fewer parts ---
# pdftocairo writes a <use> for each letter and the browser makes three elements of it, 12,000 on this page. A slow
# phone stalls on them when the CV opens. Here each line of text becomes one path. No letter moves by more than 1/128
# point.

STEPS = 64  # in a point: pdftocairo writes its letters in these steps, and whole numbers keep the file small


def one_path_per_line(svg):
    letters = {}
    # A letter can be without a path: a space.
    for name, path in re.findall(r'<g id="(glyph-[\d-]+)">\s*(?:<path d="([^"]*)"/>\s*)?</g>', svg):
        # The last M of a letter draws nothing.
        letters[name] = [(command, [round(float(value) * STEPS) for value in values.split()])
                         for command, values in re.findall(r'([MLCZ])([^MLCZ]*)', path)[:-1]]

    def draw(line):
        # Each point is counted from the one before it: a letter is written the same way each time, and gzip finds that.
        out, pen, start = '', (0, 0), (0, 0)
        for name, *place in line:
            for command, values in letters[name]:
                if command == 'Z':
                    out, pen = out + 'z', start
                    continue
                points = [value + place[i % 2] for i, value in enumerate(values)]
                out += command.lower() + ' '.join(str(p - pen[i % 2]) for i, p in enumerate(points)).replace(' -', '-')
                pen = points[-2:]
                if command == 'M':
                    start = pen
        return out

    head, rest = svg.split('<defs>')
    body = rest.split('</defs>')[1].replace('</svg>', '')
    piece = re.compile(r'<g fill="([^"]*)" fill-opacity="1">(.*?)</g>|<path [^>]*/>', re.S)
    lines = []  # colour, height on the page and letters; or a drawn line as it is
    for found in piece.finditer(body):
        if not found[1]:
            lines.append((None, None, found[0]))
            continue
        for name, x, y in re.findall(r'<use xlink:href="#([^"]+)" x="([\d.]+)" y="([\d.]+)"/>', found[2]):
            if not lines or lines[-1][:2] != (found[1], y):
                lines.append((found[1], y, []))
            lines[-1][2].append((name, round(float(x) * STEPS), round(float(y) * STEPS)))
    if piece.sub('', body).strip() or sum(len(line) for colour, _, line in lines if colour) != svg.count('<use '):
        stop('make.py does not know all that pdftocairo wrote in cv.svg.')
    return head + '\n'.join(
        f'<path fill="{colour}" transform="scale({1 / STEPS})" d="{draw(line)}"/>' if colour else line
        for colour, _, line in lines) + '\n</svg>\n'


def main():
    source = CV.read_text(encoding='utf-8')
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        shutil.copyfile(CV, folder / 'cv.tex')
        said = run(folder, 'pdflatex', '-interaction=nonstopmode', '-halt-on-error', '-synctex=1', LATEX)
        # LaTeX goes on when text sticks out of its line or when it puts another font in the place of a missing one.
        warnings = re.findall(r'^(?:Overfull|LaTeX Font Warning).*', said, re.M)
        if warnings:
            stop('LaTeX warns:\n' + '\n'.join(warnings))
        pages = re.search(r'^Pages:\s+(\d+)$', run(folder, 'pdfinfo', 'cv.pdf'), re.M)[1]
        if pages != '1':
            stop(f'The PDF has {pages} pages and must have 1. Take some space out of cv.tex.')
        run(folder, 'pdftocairo', '-svg', 'cv.pdf', 'cv.svg')
        picture = folder / 'cv.svg'
        picture.write_text(one_path_per_line(picture.read_text(encoding='utf-8')), encoding='utf-8')
        run(folder, 'pdftoppm', '-r', '200', '-png', '-singlefile', 'cv.pdf', 'cv')

        text = cv_as_html(source)
        check_same_words(text, run(folder, 'pdftotext', '-layout', 'cv.pdf', '-'))
        synctex = gzip.decompress((folder / 'cv.synctex.gz').read_bytes()).decode('utf-8', 'replace')
        data = {'source': source, 'map': line_depths(synctex, len(source.split('\n'))), 'text': text}
        (folder / 'cv-data.js').write_text(
            '// Made by make.py from cv.tex.\n'
            f'window.cvData = {json.dumps(data, ensure_ascii=False, separators=(",", ":"))};\n', encoding='utf-8')

        ONLINE.mkdir(exist_ok=True)
        for file in ('cv.pdf', 'cv.svg', 'cv.png', 'cv-data.js'):
            shutil.copyfile(folder / file, ONLINE / file)
    print('online/ is made from cv.tex: 1 page, and the HTML has the same words as the PDF.')


main()
