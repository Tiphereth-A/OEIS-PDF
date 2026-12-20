%-*- coding: utf-8 -*-

\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{oeiscommon}[2024/01/23 v0.1 Template class of Tifa's OEIS PDF]

\LoadClass[a4paper,10pt]{book}
\RequirePackage{hyperref}
\RequirePackage{amsmath}
\RequirePackage{amssymb}
\RequirePackage[vmargin=3cm]{geometry}
\RequirePackage{seqsplit}
\RequirePackage{fancyhdr}
\RequirePackage{eulervm}
\RequirePackage{fontspec}
\RequirePackage{imakeidx}

\setlength{\parindent}{0mm}

\setmonofont{Fira Code}
\makeindex[columns=9,columnsep=.5em,columnseprule]

\newcommand{\repo}{https://github.com/Tiphereth-A/OEIS-PDF}
\newcommand{\oeis}{https://oeis.org/}
\newcommand{\oeislegaldoc}{https://oeis.org/wiki/Legal\_Documents}

% Keep script-specific fonts and text direction out of the OEIS entries.
\newcommand{\oeisfont}[2][]{%
    \newfontfamily\oeislocalfont[NFSSFamily=oeislocal,#1]{#2}%
}
\newcommand{\oeisltr}[1]{#1}
\newcommand{\oeislatin}[1]{{\fontfamily{lmr}\selectfont\oeisltr{#1}}}
\newcommand{\oeismark}{\oeislatin{OEIS\textsuperscript{\textregistered}}}
\newcommand{\oeissource}{\href{\oeis}{\oeislatin{The On-Line Encyclopedia of Integer Sequences\textsuperscript{\textregistered} (\oeismark)}}}

\newenvironment{oeisguide}[1]{%
    \gdef\indexname{{\ifdefined\oeislocalfont\oeislocalfont\fi #1}}%
    \thispagestyle{empty}%
    \ifdefined\oeislocalfont
        \renewcommand{\rmdefault}{oeislocal}\rmfamily
    \fi
    \raggedright
    \setlength{\parskip}{.3em}%
}{\leavevmode\par}

\newcommand{\oeistranslationwarning}[2]{%
    {\raggedright\oeislatin{\textbf{Warning}\enspace This guide was machine-translated and may contain errors.}\par}%
    \textbf{#1}\enspace #2\par
    \smallskip\hrule\medskip
}

\newcommand{\oeiskeys}[4]{%
    \begin{enumerate}
        \item #1
        \item #2
        \item #3
        \item #4
    \end{enumerate}
}

% The list follows the guide's direction. Each expression reads left to right.
\newcommand{\oeisexample}[1]{\item \oeisltr{#1}}

\newcommand{\oeisexamples}{%
    \begin{itemize}
        \oeisexample{\texttt{0,0,1,0,1,5} \(\implies c_0=2,\ c_1=1,\ b=(0,1,5)\)}
        \oeisexample{\texttt{1,1,1,0,1,2,1,0} \(\implies c_0=0,\ c_1=3,\ b=(0,1,2,1,0)\)}
    \end{itemize}
}

\newcommand{\oeisformat}[4]{%
    \textbf{#1}\(\langle\)#2\(\rangle\) \{\(c_0\),\(c_1\)\}\(b\)
    \textit{#3} \(\dagger\) #4 1 \(\dagger\) #4 2 \ldots{} \href{\oeis}{\P}%
}

\newcommand{\oeiscompression}{%
    \oeisltr{\texttt{2,2,2,2,2,3,3,3,4,4,5,10,10} \(\implies\) \texttt{2:5,3:3,4:2,5,10:2}}%
}

% These prefixes are literal OEIS input matched by CommandGenerator.
\newcommand{\oeisformulas}{%
    \begin{itemize}
        \fontfamily{lmr}\selectfont
        \oeisexample{\(\dagger\) a(n) = xxx \(\implies\) \(\ddagger\) xxx}
        \oeisexample{\(\dagger\) Recurrence xxx \(\implies\) \(\circlearrowleft\) xxx}
        \oeisexample{\(\dagger\) G.f. xxx \(\implies\) \(\flat\) xxx}
        \oeisexample{\(\dagger\) E.g.f. xxx \(\implies\) \(\natural\) xxx}
        \oeisexample{\(\dagger\) Dirichlet g.f. xxx \(\implies\) \(\diamond\) xxx}
    \end{itemize}
}

\newcommand{\oeiscredits}[4]{%
    \paragraph{#1} \oeislatin{\href{\repo}{\repo}}\par
    #2\par
    \paragraph{#3} \oeislatin{\href{\oeislegaldoc}{\oeislegaldoc}}\par
    \paragraph{#4}\leavevmode\par
}

\newcommand{\oeisbody}{%
    \newpage
    \linespread{1.0}
    \newgeometry{includefoot,inner=1cm,outer=.5cm,vmargin=.5cm,footskip=12.0pt}
    \twocolumn
    \footnotesize
    \setcounter{page}{1}
    \pagestyle{fancy}
    \fancyhf{}
    \fancyfoot[LE,RO]{\thepage}

    \input{oeis.tex}

    \newgeometry{includefoot,hmargin=1cm,vmargin=.5cm,footskip=12.0pt}
    \footnotesize
    \setcounter{page}{1}
    \fancyhf{}
    \fancyfoot[C]{\thepage}
    \printindex
}
