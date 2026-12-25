## Nigel Marshal - CV

Created a lil repo to have a bit of a prettified CV using LaTeX. Switched to editing it on VSCode instead of Overleaf...because.


<img width="1458" alt="My CV as one page: skills, work experience and education" src="https://www.nigelmarshal.com/NigelMarshal-CV/cv.png">


## Get the ball rollin'

`pdflatex cv.tex` -> Generates the pdf

or alternatively use a combination of [VSCode's LaTeX Workshop plugin](https://marketplace.visualstudio.com/items?itemName=James-Yu.latex-workshop) and [MacTex](https://www.tug.org/mactex/mactex-download.html) to generate the pdf directly through VSCode

## How it gets onto my site

On every push to `main`, GitHub makes the [PDF](https://www.nigelmarshal.com/NigelMarshal-CV/cv.pdf) from `cv.tex` and puts it online for [my site](https://www.nigelmarshal.com). When it does not fit on one page or something else is wrong with it, the old one stays.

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
