#!/usr/bin/env python3
"""Generate the static language pages of studiols.ch.

Source of truth: index.html (French), including its I18N / META / FILMS / CATS /
FILM_MEDIA dictionaries. The script normalises the French <head> metadata and
generates en/index.html, de/index.html and it/index.html with translated static
markup, so every language URL is translated even without JavaScript.

Usage:  python3 build_i18n.py          (requires node to evaluate the dictionaries)
Check:  python3 build_i18n.py --check  (exit 1 if generated files are out of date)
"""
import json, subprocess, sys, os
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "index.html")
BASE = "https://studiols.ch"
LANGS = ["fr", "en", "de", "it"]
URL = {"fr": BASE + "/", "en": BASE + "/en/", "de": BASE + "/de/", "it": BASE + "/it/"}
LOCALE = {"fr": "fr_CH", "en": "en_US", "de": "de_CH", "it": "it_CH"}
TRACK_LABEL = {"fr": "Français", "en": "English", "de": "Deutsch", "it": "Italiano"}

META_DESC = {
 "fr": "Studio LS crée des films 3D explicatifs pour les musées, le patrimoine, l’horlogerie et l’ingénierie, en Suisse et en Europe. Essai 3D gratuit de 30 à 45 s.",
 "en": "Studio LS creates 3D explainer films for museums, heritage, horology and engineering in Switzerland and Europe. Free 3D trial film of 30 to 45 seconds.",
 "de": "Studio LS erstellt 3D-Erklärfilme für Museen, Kulturerbe, Uhrmacherei und Technik in der Schweiz und Europa. Kostenloser 3D-Testfilm von 30 bis 45 Sekunden.",
 "it": "Studio LS crea film esplicativi 3D per musei, patrimonio, orologeria e ingegneria in Svizzera e in Europa. Prova 3D gratuita di 30–45 secondi, senza impegno.",
}
OG_DESC = {
 "fr": "Films 3D explicatifs réalistes pour les musées, le patrimoine, l’horlogerie et l’ingénierie. Essai 3D gratuit de 30 à 45 secondes.",
 "en": "Realistic 3D explainer films for museums, heritage, horology and engineering. Free 3D trial of 30 to 45 seconds.",
 "de": "Realistische 3D-Erklärfilme für Museen, Kulturerbe, Uhrmacherei und Technik. Kostenloser 3D-Testfilm von 30 bis 45 Sekunden.",
 "it": "Film esplicativi 3D realistici per musei, patrimonio, orologeria e ingegneria. Prova 3D gratuita di 30–45 secondi.",
}
TW_DESC = {
 "fr": "Films 3D explicatifs réalistes pour les musées, le patrimoine, l’horlogerie et l’ingénierie en Suisse et en Europe.",
 "en": "Realistic 3D explainer films for museums, heritage, horology and engineering in Switzerland and Europe.",
 "de": "Realistische 3D-Erklärfilme für Museen, Kulturerbe, Uhrmacherei und Technik in der Schweiz und Europa.",
 "it": "Film esplicativi 3D realistici per musei, patrimonio, orologeria e ingegneria in Svizzera e in Europa.",
}
LD = {
 "fr": {
  "org": "Studio basé en Suisse spécialisé dans les films et animations 3D explicatifs réalistes pour les musées, institutions culturelles, la science, l’ingénierie, l’horlogerie et les équipes B2B en Suisse et en Europe.",
  "serviceType": ["Films explicatifs 3D", "Animation 3D pour musées et institutions culturelles", "Vidéos explicatives 3D ingénierie, science et horlogerie", "Production vidéo 3D B2B multilingue"],
  "list": "Exemples de films explicatifs 3D — Studio LS",
  "videos": [
   ["Pont en mer — Comment construire un pont en pleine mer", "Film explicatif 3D réaliste montrant comment les ingénieurs posent les fondations d’un pont en pleine mer, puis installent son tablier segment par segment."],
   ["Tunnel du Gothard — Creuser 57 km sous les Alpes", "Film explicatif 3D réaliste sur le percement du tunnel de base du Saint-Gothard sous les Alpes suisses."],
   ["Phare en mer — Construire un phare face aux vagues", "Film explicatif 3D réaliste sur l’assemblage de blocs de granit imbriqués pour un phare en pleine mer."],
   ["Montre — Résister à la pression de l’eau", "Film explicatif 3D réaliste montrant comment une montre résiste à la pression de l’eau grâce à sa couronne vissée et à ses joints."],
   ["Train à crémaillère 48 % — Ingénierie alpine suisse", "Film explicatif 3D réaliste sur la double crémaillère permettant à un train de gravir une pente de 48 %."],
   ["Tour de Pise — Stabilisation d’un monument historique", "Film explicatif 3D réaliste montrant comment les ingénieurs ont stabilisé la tour de Pise par extraction de sol."]
  ]
 },
 "en": {
  "org": "Swiss-based studio specialising in short, realistic 3D explainer films and animations for museums, cultural institutions, science, engineering, horology and B2B teams in Switzerland and Europe.",
  "serviceType": ["3D explainer films", "3D animation for museums and cultural institutions", "3D explainer videos for engineering, science and horology", "Multilingual B2B 3D video production"],
  "list": "3D explainer film examples — Studio LS",
  "videos": [
   ["Sea bridge — How to build a bridge in the open sea", "Realistic 3D explainer film showing how engineers lay the foundations of a bridge out at sea, then install its deck segment by segment."],
   ["Gotthard Tunnel — Drilling 57 km under the Alps", "Realistic 3D explainer film about the boring of the Gotthard Base Tunnel under the Swiss Alps."],
   ["Offshore lighthouse — Building a lighthouse against the waves", "Realistic 3D explainer film about assembling interlocking granite blocks for an offshore lighthouse."],
   ["Watch — Resisting water pressure", "Realistic 3D explainer film showing how a watch resists water pressure thanks to its screw-down crown and gaskets."],
   ["48% rack railway — Swiss alpine engineering", "Realistic 3D explainer film about the double rack that lets a train climb a 48% slope."],
   ["Leaning Tower of Pisa — Stabilising a historic monument", "Realistic 3D explainer film showing how engineers stabilised the Leaning Tower of Pisa by extracting soil."]
  ]
 },
 "de": {
  "org": "Studio mit Sitz in der Schweiz, spezialisiert auf kurze, realistische 3D-Erklärfilme und -Animationen für Museen, Kulturinstitutionen, Wissenschaft, Technik, Uhrmacherei und B2B-Teams in der Schweiz und Europa.",
  "serviceType": ["3D-Erklärfilme", "3D-Animation für Museen und Kulturinstitutionen", "3D-Erklärvideos für Technik, Wissenschaft und Uhrmacherei", "Mehrsprachige B2B-3D-Videoproduktion"],
  "list": "Beispiele für 3D-Erklärfilme — Studio LS",
  "videos": [
   ["Brücke im Meer — Wie man eine Brücke mitten im Meer baut", "Realistischer 3D-Erklärfilm, der zeigt, wie Ingenieure die Fundamente einer Brücke mitten im Meer setzen und dann ihr Brückendeck Segment für Segment einbauen."],
   ["Gotthardtunnel — 57 km unter den Alpen bohren", "Realistischer 3D-Erklärfilm über den Bau des Gotthard-Basistunnels unter den Schweizer Alpen."],
   ["Leuchtturm im Meer — Einen Leuchtturm gegen die Wellen bauen", "Realistischer 3D-Erklärfilm über das Zusammenfügen ineinandergreifender Granitblöcke für einen Leuchtturm im Meer."],
   ["Uhr — Dem Wasserdruck standhalten", "Realistischer 3D-Erklärfilm, der zeigt, wie eine Uhr dem Wasserdruck dank verschraubter Krone und Dichtungen standhält."],
   ["Zahnradbahn 48 % — Schweizer Alpentechnik", "Realistischer 3D-Erklärfilm über die doppelte Zahnstange, mit der ein Zug eine 48-%-Steigung erklimmt."],
   ["Schiefer Turm von Pisa — Ein historisches Monument stabilisieren", "Realistischer 3D-Erklärfilm, der zeigt, wie Ingenieure den Schiefen Turm von Pisa durch Bodenentnahme stabilisierten."]
  ]
 },
 "it": {
  "org": "Studio con sede in Svizzera specializzato in film e animazioni 3D esplicativi brevi e realistici per musei, istituzioni culturali, scienza, ingegneria, orologeria e team B2B in Svizzera e in Europa.",
  "serviceType": ["Film esplicativi 3D", "Animazione 3D per musei e istituzioni culturali", "Video esplicativi 3D per ingegneria, scienza e orologeria", "Produzione video 3D B2B multilingue"],
  "list": "Esempi di film esplicativi 3D — Studio LS",
  "videos": [
   ["Ponte in mare — Come costruire un ponte in mare aperto", "Film esplicativo 3D realistico che mostra come gli ingegneri posano le fondamenta di un ponte in mare aperto, poi installano il suo impalcato segmento dopo segmento."],
   ["Galleria del Gottardo — Scavare 57 km sotto le Alpi", "Film esplicativo 3D realistico sullo scavo della galleria di base del San Gottardo sotto le Alpi svizzere."],
   ["Faro in mare — Costruire un faro contro le onde", "Film esplicativo 3D realistico sull’assemblaggio di blocchi di granito incastrati per un faro in mare aperto."],
   ["Orologio — Resistere alla pressione dell’acqua", "Film esplicativo 3D realistico che mostra come un orologio resiste alla pressione dell’acqua grazie alla corona a vite e alle sue guarnizioni."],
   ["Treno a cremagliera 48 % — Ingegneria alpina svizzera", "Film esplicativo 3D realistico sulla doppia cremagliera che permette a un treno di salire una pendenza del 48 %."],
   ["Torre di Pisa — Stabilizzazione di un monumento storico", "Film esplicativo 3D realistico che mostra come gli ingegneri hanno stabilizzato la Torre di Pisa estraendo terreno."]
  ]
 }
}

NODE_EXTRACT = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[1], "utf8");
function grab(name) {
  const re = new RegExp("var " + name + "\\s*=\\s*");
  const m = re.exec(html);
  if (!m) throw new Error("missing " + name);
  let i = m.index + m[0].length, depth = 0, start = i, inStr = null;
  for (; i < html.length; i++) {
    const c = html[i];
    if (inStr) { if (c === "\\") { i++; continue; } if (c === inStr) inStr = null; continue; }
    if (c === '"' || c === "'" || c === String.fromCharCode(96)) { inStr = c; continue; }
    if (c === "{" || c === "[") depth++;
    if (c === "}" || c === "]") { depth--; if (depth === 0) { i++; break; } }
  }
  return eval("(" + html.slice(start, i) + ")");
}
const I18N = grab("I18N");
process.stdout.write(JSON.stringify({ I18N, META: grab("META"), FILMS: grab("FILMS"), CATS: grab("CATS"), FILM_MEDIA: grab("FILM_MEDIA") }));
"""


def extract(path):
    out = subprocess.run(["node", "-e", NODE_EXTRACT, path], check=True, capture_output=True, text=True)
    return json.loads(out.stdout)


def inner_html(el):
    return "".join(str(c) for c in el.contents)


def set_inner(el, html):
    el.clear()
    frag = BeautifulSoup(html, "html.parser")
    for c in list(frag.contents):
        el.append(c)


def set_meta(soup, attr, key, value):
    tag = soup.find("meta", attrs={attr: key})
    if tag is None:
        raise SystemExit("missing meta " + key)
    tag["content"] = value


def build(lang, src_html, data):
    soup = BeautifulSoup(src_html, "html.parser")
    I18N = data["I18N"]
    dict_ = dict(I18N.get(lang, {}))
    films = data["FILMS"]
    cats = data["CATS"]
    media = data["FILM_MEDIA"]
    meta = data["META"][lang]

    soup.html["lang"] = lang
    soup.title.string = meta["title"]
    set_meta(soup, "name", "description", META_DESC[lang])
    soup.find("link", rel="canonical")["href"] = URL[lang]
    set_meta(soup, "property", "og:url", URL[lang])
    set_meta(soup, "property", "og:locale", LOCALE[lang])
    for t in soup.find_all("meta", attrs={"property": "og:locale:alternate"}):
        t.decompose()
    anchor = soup.find("meta", attrs={"property": "og:locale"})
    for other in LANGS:
        if other == lang:
            continue
        m = soup.new_tag("meta")
        m["property"] = "og:locale:alternate"
        m["content"] = LOCALE[other]
        anchor.insert_after(m)
        anchor = m
    og_title = meta["title"]
    for suffix in (" (Suisse)", " (Switzerland)", " (Schweiz)", " (Svizzera)"):
        og_title = og_title.replace(suffix, "")
    set_meta(soup, "property", "og:title", og_title)
    set_meta(soup, "property", "og:description", OG_DESC[lang])
    set_meta(soup, "property", "og:image", BASE + "/og.jpg")
    set_meta(soup, "name", "twitter:title", og_title)
    set_meta(soup, "name", "twitter:description", TW_DESC[lang])
    set_meta(soup, "name", "twitter:image", BASE + "/og.jpg")

    ld_tag = soup.find("script", attrs={"type": "application/ld+json"})
    ld = json.loads(ld_tag.string)
    L = LD[lang]
    for node in ld["@graph"]:
        if node["@type"] == "ProfessionalService":
            node["image"] = BASE + "/og.jpg"
            node["description"] = L["org"]
            node["serviceType"] = L["serviceType"]
        elif node["@type"] == "WebPage":
            node["@id"] = URL[lang] + "#webpage"
            node["url"] = URL[lang]
            node["name"] = meta["title"]
            node["inLanguage"] = lang
        elif node["@type"] == "ItemList":
            node["name"] = L["list"]
            node["inLanguage"] = lang
            for item, pair in zip(node["itemListElement"], L["videos"]):
                item["name"] = pair[0]
                item["description"] = pair[1]
    ld_tag.string = "\n" + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "\n"

    if lang != "fr":
        for attr, setter in (("data-i18n", "text"), ("data-i18n-html", "html"), ("data-i18n-alt", "alt"), ("data-i18n-ph", "ph"), ("data-i18n-aria", "aria")):
            for el in soup.find_all(attrs={attr: True}):
                key = el[attr]
                if key == "videoAria":
                    el["aria-label"] = films[0]["caption"][lang]
                    continue
                if key not in dict_:
                    raise SystemExit(lang + ": missing key " + key)
                val = dict_[key]
                if setter == "text":
                    el.string = val
                elif setter == "html":
                    set_inner(el, val)
                elif setter == "alt":
                    el["alt"] = val
                elif setter == "ph":
                    el["placeholder"] = val
                else:
                    el["aria-label"] = val
        f0 = films[0]
        soup.find(id="stageCat").string = cats[f0["cat"]][lang]
        soup.find(id="stageTitle").string = f0["title"][lang]
        soup.find(id="stageDesc").string = f0["desc"][lang]
        soup.find(id="showcaseVideo")["aria-label"] = f0["caption"][lang]
        for pill in soup.select(".lang-pills .chip-btn"):
            on = pill.get("data-langcode") == lang
            pill["aria-pressed"] = "true" if on else "false"
            if on:
                soup.find(id="subtitle").string = pill["data-sub"]
                soup.find(id="voiceLabel").string = pill["data-voice"]

    for b in soup.select(".lang-switch button"):
        b["aria-pressed"] = "true" if b.get("data-lang") == lang else "false"

    f0 = films[0]
    m = media.get(f0["id"], {"clean": False})
    video = soup.find(id="showcaseVideo")
    for t in video.find_all("track"):
        t.decompose()
    source = soup.find(id="videoSource")
    if m.get("clean"):
        source["src"] = "/" + f0["id"] + "-clean.mp4"
        tr = soup.new_tag("track")
        tr["kind"] = "subtitles"
        tr["src"] = "/subtitles/" + f0["id"] + "." + lang + ".vtt"
        tr["srclang"] = lang
        tr["label"] = TRACK_LABEL[lang]
        tr["default"] = ""
        source.insert_after(tr)
    else:
        source["src"] = m.get("src", f0["src"])
    note = soup.find(id="voiceNote")
    note.string = dict_.get("voiceNote", "")
    if m.get("clean") and lang != "en":
        if note.has_attr("hidden"):
            del note["hidden"]
    else:
        note["hidden"] = ""

    out = str(soup)
    if not out.lstrip().lower().startswith("<!doctype"):
        out = "<!doctype html>\n" + out
    if not out.endswith("\n"):
        out += "\n"
    return out


def main():
    check = "--check" in sys.argv
    src_html = open(SRC, encoding="utf-8").read()
    data = extract(SRC)
    fr = data["I18N"].setdefault("fr", {})
    soup = BeautifulSoup(src_html, "html.parser")
    for attr in ("data-i18n", "data-i18n-html", "data-i18n-alt", "data-i18n-ph"):
        for el in soup.find_all(attrs={attr: True}):
            k = el[attr]
            if attr == "data-i18n-alt":
                fr.setdefault(k, el.get("alt", ""))
            elif attr == "data-i18n-ph":
                fr.setdefault(k, el.get("placeholder", ""))
            elif attr == "data-i18n-html":
                fr.setdefault(k, inner_html(el))
            else:
                fr.setdefault(k, el.get_text())
    import re
    for k, v in re.findall(r'I18N\.fr\.(\w+)\s*=\s*"((?:[^"\\]|\\.)*)";', src_html):
        fr[k] = json.loads('"' + v + '"')
    stale = []
    for lang in LANGS:
        path = SRC if lang == "fr" else os.path.join(ROOT, lang, "index.html")
        new = build(lang, src_html, data)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old != new:
            stale.append(os.path.relpath(path, ROOT))
            if not check:
                os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
                open(path, "w", encoding="utf-8").write(new)
                if lang == "fr":
                    src_html = new
    if check:
        print("out of date: " + ", ".join(stale) if stale else "up to date")
        sys.exit(1 if stale else 0)
    print("generated: " + (", ".join(stale) if stale else "no changes"))


if __name__ == "__main__":
    main()
