## Nigel Marshal - CV

Created a lil repo to have a bit of a prettified CV using LaTeX. Switched to editing it on VSCode instead of Overleaf...because.


<img width="1458" alt="My CV as one page: skills, work experience and education" src="https://www.nigelmarshal.com/NigelMarshal-CV/cv.png">


## Get the ball rollin'

`pdflatex cv.tex` -> Generates the pdf

or alternatively use a combination of [VSCode's LaTeX Workshop plugin](https://marketplace.visualstudio.com/items?itemName=James-Yu.latex-workshop) and [MacTex](https://www.tug.org/mactex/mactex-download.html) to generate the pdf directly through VSCode

## How it gets onto my site

On every push to `main`, GitHub runs `make.py`, which makes these files from `cv.tex`, and puts them online for [my site](https://www.nigelmarshal.com):

- [cv.pdf](https://www.nigelmarshal.com/NigelMarshal-CV/cv.pdf)
- [cv.png](https://www.nigelmarshal.com/NigelMarshal-CV/cv.png), the picture above
- `cv.svg` and `cv-data.js`, for the site

`make.py` stops when the PDF is not exactly one page, when `cv.tex` uses a LaTeX command the script does not know, or when its HTML version of the CV does not have the same words as the PDF. Then the check on GitHub is red and the old CV stays online.

A pull request makes the files too, but does not put them online: they are in the run, under Artifacts, for one day. Or make them here, with pdflatex and [poppler](https://poppler.freedesktop.org) (`brew install poppler`):

```sh
python3 make.py   # writes online/
```

## VSCode User Settings for LaTeX

```json
"latex-workshop.latex.tools": [{
        "name": "latexmk",
        "command": "latexmk",
        "args": [
            "-synctex=1",
            "-interaction=nonstopmode",
            "-file-line-error",
            "-pdf",
            "-outdir=%OUTDIR%",
            "%DOC%"
        ],
        "env": {}
    },
    {
        "name": "xelatex",
        "command": "xelatex",
        "args": [
            "-synctex=1",
            "-interaction=nonstopmode",
            "-file-line-error",
            "%DOC%"
        ],
        "env": {}
    },
    {
        "name": "pdflatex",
        "command": "pdflatex",
        "args": [
            "-synctex=1",
            "-interaction=nonstopmode",
            "-file-line-error",
            "%DOC%"
        ],
        "env": {}
    },
    {
        "name": "bibtex",
        "command": "bibtex",
        "args": [
            "%DOCFILE%"
        ],
        "env": {}
    }
],

"latex-workshop.latex.recipes": [{
        "name": "pdfLaTeX",
        "tools": [
            "pdflatex"
        ]
    },
    {
        "name": "latexmk 🔃",
        "tools": [
            "latexmk"
        ]
    },
    {
        "name": "xelatex",
        "tools": [
            "xelatex"
        ]
    },
    {
        "name": "pdflatex ➞ bibtex ➞ pdflatex`×2",
        "tools": [
            "pdflatex",
            "bibtex",
            "pdflatex",
            "pdflatex"
        ]
    },
    {
        "name": "xelatex ➞ bibtex ➞ xelatex`×2",
        "tools": [
            "xelatex",
            "bibtex",
            "xelatex",
            "xelatex"
        ]
    }
]
```

## Authors

- [@NigelMarshal](https://www.github.com/NigelMarshal)
