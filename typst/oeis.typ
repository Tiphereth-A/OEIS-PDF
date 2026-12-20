// Shared layout for the generated oeis-pdf-<language>.typ reading guides.
#let entries = json("oeis.json")
#let oeis = "https://oeis.org/"
#let repo = "https://github.com/Tiphereth-A/OEIS-PDF"
#let legal = oeis + "wiki/Legal_Documents"
#let accent = rgb("#145b69")
#let rule = rgb("#a9c1c4")
#let guide-fonts = (
  ar: "Noto Naskh Arabic", fa: "Noto Naskh Arabic", ur: "Noto Naskh Arabic",
  he: "Noto Serif Hebrew", bn: "Noto Serif Bengali", gu: "Noto Serif Gujarati",
  hi: "Noto Serif Devanagari", mr: "Noto Serif Devanagari", kn: "Noto Serif Kannada",
  ta: "Noto Serif Tamil", th: "Noto Serif Thai", ja: "Noto Serif JP", ko: "Noto Serif KR",
  zh-hans: "Noto Serif SC", zh-hant: "Noto Serif TC",
)

#let mono(body) = text(font: "DejaVu Sans Mono", size: 0.9em, body)
#let latin(body) = box(text(lang: "en", dir: ltr, font: "Libertinus Serif", body))
#let oeis-mark() = latin[OEIS®]
#let source-link() = link(oeis, latin[The On-Line Encyclopedia of Integer Sequences® (OEIS®)])
#let mark(symbol) = text(font: "New Computer Modern Math", fill: accent, symbol)

#let translation-warning(title, message) = block(spacing: 1.1em)[
  #set text(size: 0.92em)
  #latin[*Warning*  This guide was machine-translated and may contain errors.] \
  *#title* #message
]
#let section(title) = block(above: 1.6em, below: 0.8em, sticky: true)[
  #text(size: 1.35em, weight: "bold", fill: accent, title)
]
#let keys(..items) = enum(..items.pos())
#let examples() = block(spacing: 1em)[
  #latin[#box(width: 9em, mono[0,0,1,0,1,5]) $==> c_0 = 2, quad c_1 = 1, quad b = (0,1,5)$] \
  #latin[#box(width: 9em, mono[1,1,1,0,1,2,1,0]) $==> c_0 = 0, quad c_1 = 3, quad b = (0,1,2,1,0)$]
]
#let entry-format(id, offset, name, formula) = context block[
  #let direction = text.dir
  #let field(content) = box(text(dir: direction, content))
  #set text(dir: ltr)
  *#field(id)*⟨#field(offset)⟩ {$c_0$, $c_1$} $b$
  _#field(name)_ #mark("†") #field(formula) 1 #mark("†") #field(formula) 2 … #link(oeis)[¶]
]
#let compression() = latin[
  #mono[2,2,2,2,2,3,3,3,4,4,5,10,10] $==>$ #mono[2:5,3:3,4:2,5,10:2]
]
#let formulas() = block(spacing: 1em)[
  #set par(spacing: 0.55em)
  #for (prefix, symbol) in (
    ("a(n) =", "‡"), ("Recurrence", "↺"), ("G.f.", "♭"),
    ("E.g.f.", "♮"), ("Dirichlet g.f.", "⋄"),
  ) {
    latin[#mark("†") #box(width: 7.5em)[#prefix xxx] $==>$ #mark(symbol) xxx]
    parbreak()
  }
]
#let credits(scripts, notice, documents, sequences) = {
  block(spacing: 1.2em, line(length: 100%, stroke: 0.6pt + rule))
  [*#scripts* #latin[#link(repo)]]
  parbreak()
  notice
  parbreak()
  [*#documents* #latin[#link(legal)]]
  if entries.len() > 0 {
    section(context link(query(metadata).first().location())[#sequences ↓])
  }
}

// Keep long, unspaced expressions and large integers within their columns.
#let wrap(s) = s.replace(regex("\\S{24}"), m => m.text + "\u{200b}")
#let entry(seq) = par[
  #metadata(seq.id)#link(<index>)[*#seq.id*]#if seq.offset != "" [⟨#seq.offset⟩]
  #mono(wrap(seq.terms.replace(",", ",\u{200b}")))
  #emph(wrap(seq.name))
  #for (symbol, formula) in seq.formulas [
    #mark(symbol)~#wrap(formula)
  ]
  #link(oeis + seq.id + "/")[¶]
]

#let sequence-index() = context {
  let items = query(metadata).sorted(key: item => item.value)
  for item in items {
    let loc = item.location()
    let number = counter(page).at(loc).first()
    block(width: 100%, below: 0.55em)[
      #link(loc)[#item.value #h(1fr) #text(fill: black, str(number))]
    ]
  }
}

#let book(lang, index-title, is-rtl: false, guide) = {
  set document(title: "OEIS-PDF (" + lang + ")")
  set page(paper: "a4", margin: (x: 22mm, y: 19mm))
  set text(font: "Libertinus Serif", lang: "en", dir: ltr, size: 11pt)
  show link: set text(fill: accent)
  let local-font = guide-fonts.at(lang, default: "Libertinus Serif")
  let direction = if is-rtl { rtl } else { ltr }
  {
    set text(font: local-font, lang: lang.split("-").first(), dir: direction)
    set text(size: 10pt) if lang == "ta"
    set par(leading: 0.65em, spacing: 1em)
    text(size: 25pt, weight: "bold", fill: accent, oeis-mark())
    h(1fr)
    latin[#mono(upper(lang))]
    block(spacing: 1em, line(length: 100%, stroke: 0.8pt + accent))
    guide
  }
  if entries.len() > 0 {
    set page(margin: (x: 10mm, top: 10mm, bottom: 14mm), columns: 2, numbering: "1")
    set columns(gutter: 5mm)
    set text(size: 8pt, hyphenate: false, ligatures: false)
    set par(leading: 0.45em, spacing: 0.8em)
    counter(page).update(1)
    for seq in entries { entry(seq) }

    set page(columns: 1)
    set text(size: 10pt)
    counter(page).update(1)
    align(if is-rtl { right } else { left })[
      #heading(text(font: local-font, dir: direction, size: 18pt, fill: accent, index-title)) <index>
    ]
    line(length: 100%, stroke: 0.6pt + rule)
    set par(spacing: 0pt)
    columns(5, gutter: 7mm, sequence-index())
  }
}
