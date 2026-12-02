"""Build the Zenodo deposit package for the blog: one PDF and one metadata record per article,
plus the "PPPs en Crisis / The PPP Crisis" working paper (Spanish and English editions).

Run from the blog folder:
    ~/mylab/obsidian-tools/venv/bin/python tools/zenodo/build.py OUT_DIR

Reads tools/zenodo/dois.json ({record_id: doi}) when it exists, so the PDFs carry their DOI;
without it the PDFs say the DOI is pending. Needs pandoc and typst on the PATH.
"""
import json, re, subprocess, sys, pathlib, datetime

BLOG = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(sys.argv[1]).resolve()
SITE = "https://jcordovilla.github.io/infragob"
ORCID = "0009-0007-0693-5981"
AUTHOR = "José Cordovilla"
CREATOR = {"name": "Cordovilla, José", "orcid": ORCID}
# images that are not his to license (stock): kept on the blog, left out of the deposit
NO_DEPOSIT_IMAGES = {"pge-2021-portada.jpg"}
MISSING = []

MES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
MONTH = "January February March April May June July August September October November December".split()
KW = {
    "ppp": ("colaboración público-privada", "public-private partnerships"),
    "gestion": ("gestión de infraestructuras", "infrastructure asset management"),
    "politica": ("política de infraestructuras", "infrastructure policy"),
    "profesion": ("profesión de ingeniero", "engineering profession"),
    "sector": ("sector de ingeniería y construcción", "engineering and construction industry"),
}
T = {
    "es": dict(orig_li="Publicado originalmente en LinkedIn el {d}", orig_blog="Publicado originalmente en el blog Infraestructuras y Gobernanza el {d}",
               web="Versión web", cite="Cómo citar", pending="DOI pendiente de asignar",
               lic="Texto con licencia Creative Commons Atribución-CompartirIgual 4.0 Internacional (CC BY-SA 4.0). Las imágenes de terceros conservan la licencia indicada en su pie.",
               omitted="[Ilustración de portada omitida en esta edición por tratarse de una imagen de banco con licencia restringida.]"),
    "en": dict(orig_li="Originally published on LinkedIn on {d}", orig_blog="Originally published on the blog Infraestructuras y Gobernanza on {d}",
               web="Web version", cite="How to cite", pending="DOI to be assigned",
               lic="Text licensed under Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0). Third-party images keep the licence given in their caption.",
               omitted="[Cover illustration omitted in this edition: it is a stock image under a restricted licence.]"),
}


def fdate(d, lang):
    y, m, dd = map(int, d.split("-"))
    return f"{dd} de {MES[m-1]} de {y}" if lang == "es" else f"{dd} {MONTH[m-1]} {y}"


def read_post(p):
    raw = p.read_text()
    fm, body = raw.split("---", 2)[1:]
    meta = {}
    for line in fm.strip().splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            v = v.strip()
            if v.startswith("[") and v.endswith("]"):
                v = [x.strip() for x in v[1:-1].split(",") if x.strip()]
            elif len(v) >= 2 and v[0] == v[-1] == '"':
                v = v[1:-1].replace('\\"', '"')
            meta[k.strip()] = v
    meta["date"] = str(meta["date"])[:10]
    meta["slug"] = meta.get("slug") or p.name[11:-3]
    meta["lang"] = meta.get("lang", "es")
    return meta, body


def clean_body(body, lang, demote=0):
    out = []
    for line in body.splitlines():
        s = line.strip()
        if re.match(r"^\[(<-|->|Go to|Go back)", s):          # series navigation to LinkedIn
            continue
        m = re.match(r"^!\[[^\]]*\]\(\{\{ site\.baseurl \}\}/assets/img/([^)]+)\)$", s)
        if m and m.group(1) in NO_DEPOSIT_IMAGES:
            out.append(f"_{T[lang]['omitted']}_")
            continue
        if re.match(r"^!\[[^\]]*\]\((https://www\.linkedin\.com//:0|https://media\.licdn\.com)", s):
            MISSING.append(1)        # lost image: shown as a gap; such a record is held back from upload
            out.append("**[IMAGEN PERDIDA / MISSING IMAGE]**")
            continue
        # the English PPP parts carry an old NC licence note; JC chose CC BY-SA for the deposit (1 Dec 2026)
        line = re.sub(r" All the articles in this PPP monographic series have been registered.*$", "_", line)
        if demote and line.startswith("#"):
            line = "#" * demote + line
        out.append(line)
    b = "\n".join(out)
    b = b.replace("{{ site.baseurl }}/assets/", str(BLOG / "assets") + "/")
    b = b.replace("{{ site.baseurl }}", SITE)
    return b


def to_typst(md):
    r = subprocess.run(["pandoc", "-f", "markdown-implicit_figures-yaml_metadata_block+raw_html", "-t", "typst", "--wrap=none"],
                       input=md, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr)
    t = r.stdout
    t = t.replace("#box(image(", "#block(width: 100%, image(")

    def fmt(mo):  # some blog files are JPEGs saved with a .png name: tell Typst the real format
        path = mo.group(1)
        try:
            head = open(path, "rb").read(4)
        except OSError:
            return mo.group(0)
        kind = "jpg" if head[:2] == b"\xff\xd8" else "png" if head == b"\x89PNG" else None
        return f'image("{path}", format: "{kind}")' if kind else mo.group(0)
    return re.sub(r'image\("(/[^"]+\.(?:png|jpe?g))"\)', fmt, t, flags=re.I)


def tstr(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


TEMPLATE = r'''
#set document(title: TITLE, author: "José Cordovilla")
#set text(font: ("Helvetica Neue",), size: 10pt, fill: rgb("#1e2640"), lang: LANG, hyphenate: false)
#set par(leading: 0.72em, spacing: 1.15em, justify: false)
#set page(paper: "a4", margin: (x: 2.4cm, top: 2.3cm, bottom: 2.4cm),
  footer: context [
    #set text(size: 7.5pt, fill: rgb("#6b7085"))
    #FOOT #h(1fr) #counter(page).display()
  ])
#show heading: set text(font: "Source Serif 4", weight: 600, fill: rgb("#1e2640"))
#show heading.where(level: 1): set text(size: 15pt)
#show heading.where(level: 2): set text(size: 13pt)
#show heading.where(level: 3): set text(size: 11.5pt)
#show heading.where(level: 4): set text(size: 10.5pt)
#show heading: it => block(above: 1.5em, below: 0.7em, it)
#show link: set text(fill: rgb("#1e2640"))
#show link: underline.with(stroke: 0.5pt + rgb("#00b764"), offset: 2pt)
#show quote: set text(font: "Source Serif 4", style: "italic", size: 10.5pt)
#show quote: it => pad(left: 1.4em, it)
#show image: it => align(center, it)
#let hr = line(length: 100%, stroke: 0.5pt + rgb("#dcd9d4"))
#let horizontalrule = block(above: 1.2em, below: 1.2em, hr)
'''


def front(title, lang, lines, cite, doi, subtitle=None):
    t = T[lang]
    s = f"#block(below: 0.4em, text(font: \"Source Serif 4\", weight: 600, size: 21pt, {tstr(title)}))\n"
    if subtitle:
        s += f"#block(below: 0.6em, text(font: \"Source Serif 4\", size: 12pt, fill: rgb(\"#4a5068\"), {tstr(subtitle)}))\n"
    s += (f"#block(above: 1em, below: 0.3em, text(size: 10.5pt)[{AUTHOR} #h(0.6em) "
          f"#text(size: 8.5pt, fill: rgb(\"#4a5068\"))[ORCID #link(\"https://orcid.org/{ORCID}\")[{ORCID}]]])\n")
    s += "#block(below: 1.2em, text(size: 8.5pt, fill: rgb(\"#4a5068\"))[\n"
    for ln in lines:
        s += ln + " \\\n"
    s += "])\n#hr\n#v(0.6em)\n"
    return s


def back(lang, cite, year):
    t = T[lang]
    return (f"\n#v(1.6em)\n#hr\n#block(above: 0.8em, text(size: 8.5pt, fill: rgb(\"#4a5068\"))[\n"
            f"*{t['cite']}:* {cite} \\\n© {year} {AUTHOR}. {t['lic']}\n])\n")


def esc(s):
    return re.sub(r"([#\[\]$*_`<>@\\])", r"\\\1", s)


def cite_line(title, year, doi, lang):
    d = f"#link(\"https://doi.org/{doi}\")[https://doi.org/{doi}]" if doi else f"_{T[lang]['pending']}_"
    return f"Cordovilla, J. ({year}). {esc(title)}. Zenodo. {d}"


def compile_pdf(src, pdf):
    tf = pdf.with_suffix(".typ")
    tf.write_text(src)
    subprocess.run(["typst", "compile", "--root", "/", str(tf), str(pdf)], check=True)
    tf.unlink()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dois_f = BLOG / "tools/zenodo/dois.json"
    dois = json.loads(dois_f.read_text()) if dois_f.exists() else {}
    posts = sorted((BLOG / "_posts").glob("*.md"))
    records = []

    # 1. articles
    for p in posts:
        m, body = read_post(p)
        if m.get("layout") != "post" or not m.get("topics"):
            continue
        lang, rid = m["lang"], m["slug"]
        t, year, doi = T[lang], m["date"][:4], dois.get(m["slug"])
        url = f"{SITE}/{m['slug']}/"
        li = m.get("linkedin_url")
        orig = (t["orig_li"] if li else t["orig_blog"]).format(d=fdate(m["date"], lang))
        lines = [f"{esc(orig)}.",   # provenance as text; the blog is the only link (JC, 1 Dec 2026)
                 f"{t['web']}: #link(\"{url}\")[{esc(url)}]"]
        cite = cite_line(m["title"], year, doi, lang)
        MISSING.clear()
        src = (TEMPLATE.replace("TITLE", tstr(m["title"])).replace("LANG", tstr(lang))
               .replace("#FOOT", f"Cordovilla, J. ({year}). {esc(m['title'])}")
               + front(m["title"], lang, lines, cite, doi)
               + to_typst(clean_body(body, lang)) + back(lang, cite, year))
        hold = len(MISSING)
        pdf = OUT / f"{m['date']}-{m['slug']}.pdf"
        compile_pdf(src, pdf)
        desc = (m.get("summary") or m.get("excerpt") or "").strip()
        note = orig + f". {t['web']}: {url}"
        rel = [{"identifier": url, "relation": "isVariantFormOf", "resource_type": "publication-other", "scheme": "url"}]
        records.append({
            "id": rid, "file": pdf.name, "missing_images": hold, "series": m.get("series"), "series_part": m.get("series_part"),
            "metadata": {
                "upload_type": "publication", "publication_type": "other",
                "title": m["title"], "creators": [CREATOR], "publication_date": m["date"],
                "description": f"<p>{desc}</p><p>{note}</p>", "access_right": "open", "license": "cc-by-sa-4.0",
                "language": "spa" if lang == "es" else "eng",
                "keywords": ["infraestructuras" if lang == "es" else "infrastructure"] + [KW[k][0 if lang == "es" else 1] for k in m["topics"]],
                "related_identifiers": rel,
            }})

    # 2. working paper: PPPs en Crisis (es) + The PPP Crisis (en)
    wp_files = []
    for lang, series, title, sub in [
        ("es", "PPPs en Crisis", "PPPs en Crisis", "Monográfico en siete partes"),
        ("en", "PPP Crisis", "The PPP Crisis", "A monographic series in seven parts")]:
        parts = sorted([read_post(p) for p in posts if read_post(p)[0].get("series") == series],
                       key=lambda mb: int(mb[0]["series_part"]))
        t, first = T[lang], parts[0][0]
        year, doi = first["date"][:4], dois.get("ppps-en-crisis")
        if lang == "es":
            orig = f"Publicado originalmente en el blog Infraestructuras y Gobernanza entre el {fdate(parts[0][0]['date'], lang)} y el {fdate(parts[-1][0]['date'], lang)}."
        else:
            orig = f"Originally published on LinkedIn between {fdate(parts[0][0]['date'], lang)} and {fdate(parts[-1][0]['date'], lang)}."
        lines = [esc(orig), f"{t['web']}: #link(\"{SITE}/\")[{esc(SITE)}]"]
        cite = cite_line("PPPs en Crisis / The PPP Crisis", year, doi, lang)
        body = ""
        for i, (m, b) in enumerate(parts):
            body += ("\n#pagebreak()\n" if i else "") + f"\n#heading(level: 1, {tstr(m['title'])})\n" + to_typst(clean_body(b, lang, demote=1))
        src = (TEMPLATE.replace("TITLE", tstr(title)).replace("LANG", tstr(lang))
               .replace("#FOOT", f"Cordovilla, J. ({year}). PPPs en Crisis / The PPP Crisis")
               + front(title, lang, lines, cite, doi, subtitle=sub) + body + back(lang, cite, year))
        pdf = OUT / f"2019-ppps-en-crisis-{lang}.pdf"
        compile_pdf(src, pdf)
        wp_files.append(pdf.name)
    records.insert(0, {
        "id": "ppps-en-crisis", "files": wp_files,
        "metadata": {
            "upload_type": "publication", "publication_type": "workingpaper",
            "title": "PPPs en Crisis / The PPP Crisis", "creators": [CREATOR], "publication_date": "2019-05-01",
            "description": ("<p>Monográfico en siete partes sobre la crisis del modelo convencional de colaboración público-privada en infraestructuras: "
                            "introducción, historia, modelo vigente, financiación, eficiencia, valor a largo plazo y evolución. Edición en español (mayo de 2019) "
                            "y edición en inglés (octubre y noviembre de 2019).</p>"
                            "<p>A seven-part monograph on the crisis of the conventional public-private partnership model for infrastructure: introduction, history, "
                            "current model, financing, efficiency, long-term value and evolution. Spanish edition (May 2019) and English edition (October and November 2019).</p>"),
            "access_right": "open", "license": "cc-by-sa-4.0", "language": "spa",
            "keywords": ["colaboración público-privada", "public-private partnerships", "infraestructuras", "infrastructure", "PPP", "concesiones"],
            "related_identifiers": [{"identifier": f"{SITE}/", "relation": "isVariantFormOf", "resource_type": "publication-other", "scheme": "url"}],
        }})
    (OUT / "records.json").write_text(json.dumps(records, ensure_ascii=False, indent=1))
    print(f"{len(records)} records, PDFs in {OUT}")


if __name__ == "__main__":
    main()
