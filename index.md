---
layout: default
title: Inicio
home: true
---

<div class="home-grid">
<aside class="rail">
<div class="rail-inner">
<div class="intro-block">
<img class="portrait-sm" src="{{ site.baseurl }}/assets/img/jc-portrait-square.jpg" alt="José Cordovilla" width="96" height="96">
<div>
<p class="intro">Escribo sobre gobernanza en infraestructuras, colaboración público-privada y transparencia en las políticas de inversión pública.</p>
<p class="intro-en" lang="en">I write about infrastructure governance, public-private partnerships and transparency in public investment policy.</p>
</div>
</div>

<p class="series-line">Series: <a href="{{ site.baseurl }}/que-venderemos-los-ingenieros/">Los ingenieros en la era de la IA</a> (2 artículos) y <a href="#monografico">PPPs en Crisis</a> (7 capítulos, en español e inglés).</p>

<p class="rail-label">Idioma</p>
<nav class="topics langs" aria-label="Idioma">
  <button data-lang="all" aria-pressed="true">Todos</button>
  <button data-lang="es" aria-pressed="false">Español</button>
  <button data-lang="en" aria-pressed="false" lang="en">English</button>
</nav>

<p class="rail-label">Temas</p>
<nav class="topics subjects" aria-label="Temas">
  <button data-topic="all" aria-pressed="true">Todos</button>
  <button data-topic="ppp" aria-pressed="false">PPP y concesiones</button>
  <button data-topic="gestion" aria-pressed="false">Gestión y financiación</button>
  <button data-topic="politica" aria-pressed="false">Política pública</button>
  <button data-topic="profesion" aria-pressed="false">Profesión e IA</button>
  <button data-topic="sector" aria-pressed="false">Sector</button>
</nav>
</div>
</aside>

<div class="list">
{% comment %}
  The list builds itself from the posts. A post appears here when its header has
  "topics:" (ppp, gestion, politica, profesion, sector). English posts carry "lang: en".
  Optional: "list_title:" and "summary:" override the title and the excerpt shown here;
  "external_url:" with "layout: external" lists a page that lives elsewhere.
{% endcomment %}
{% assign months = "enero,feb.,marzo,abril,mayo,junio,julio,agosto,sept.,oct.,nov.,dic." | split: "," %}
{% assign listed = site.posts | where_exp: "p", "p.topics" %}
{% assign by_year = listed | group_by_exp: "p", "p.date | date: '%Y'" %}
{% for year in by_year %}
<section class="year-block">
  <h2 class="year">{{ year.name }}</h2>
{% for p in year.items %}{% assign m = p.date | date: "%-m" | minus: 1 %}{% assign plang = p.lang | default: "es" %}
  <article class="entry" data-lang="{{ plang }}" data-topics="{{ p.topics | join: ' ' }}">
    <span class="post-date">{{ p.date | date: "%-d" }} {{ months[m] }}</span>
    <div><h3 class="entry-title">{% if p.external_url %}<a href="{{ p.external_url }}" class="external" target="_blank" rel="noopener">{% else %}<a {% if plang == "en" %}lang="en" {% endif %}href="{{ p.url | relative_url }}">{% endif %}{{ p.list_title | default: p.title }}</a>{% if plang == "en" %} <span class="lang-en" lang="en">(in English)</span>{% endif %}</h3>
    <p{% if plang == "en" %} lang="en"{% endif %}>{{ p.summary | default: p.excerpt | strip_html | strip }}</p></div>
  </article>
{% endfor %}
</section>
{% endfor %}

<section id="monografico">
<h2 class="year">PPPs en Crisis, monográfico en siete capítulos</h2>

<p class="article-excerpt">Análisis en siete capítulos sobre la crisis del modelo convencional de colaboración público-privada en infraestructuras: historia, dinámicas, argumentos y principios para su evolución.</p>

<table class="mono-table">
  <thead>
    <tr><th></th><th>Español</th><th><span lang="en">English</span></th></tr>
  </thead>
  <tbody>
    <tr><td>1. Intro</td><td><a href="{{ site.baseurl }}/ppps-en-crisis-1/">PPPs en Crisis (1). Intro</a></td><td><span lang="en"><a href="{{ site.baseurl }}/ppp-crisis-1-intro/">Part One: Intro</a></span></td></tr>
    <tr><td>2. Historia</td><td><a href="{{ site.baseurl }}/ppps-en-crisis-2/">PPPs en Crisis (2). Historia</a></td><td><span lang="en"><a href="{{ site.baseurl }}/ppp-crisis-2-history/">Part Two: History</a></span></td></tr>
    <tr><td>3. El modelo vigente</td><td><a href="{{ site.baseurl }}/ppps-en-crisis-3/">PPPs en Crisis (3). El modelo vigente</a></td><td><span lang="en"><a href="{{ site.baseurl }}/ppp-crisis-3-current-model/">Part Three: The Current Model</a></span></td></tr>
    <tr><td>4. Financiación</td><td><a href="{{ site.baseurl }}/ppps-en-crisis-4/">PPPs en Crisis (4). Financiación</a></td><td><span lang="en"><a href="{{ site.baseurl }}/ppp-crisis-4-financing/">Part Four: Financing</a></span></td></tr>
    <tr><td>5. Eficiencia</td><td><a href="{{ site.baseurl }}/ppps-en-crisis-5/">PPPs en Crisis (5). Eficiencia</a></td><td><span lang="en"><a href="{{ site.baseurl }}/ppp-crisis-5-efficiency/">Part Five: Efficiency</a></span></td></tr>
    <tr><td>6. Valor a largo plazo</td><td><a href="{{ site.baseurl }}/ppps-en-crisis-6/">PPPs en Crisis (6). Valor a largo plazo</a></td><td><span lang="en"><a href="{{ site.baseurl }}/ppp-crisis-6-long-term-value/">Part Six: Long-term Value Creation</a></span></td></tr>
    <tr><td>7. Evolución</td><td><a href="{{ site.baseurl }}/ppps-en-crisis-7/">PPPs en Crisis (7). Evolución</a></td><td><span lang="en"><a href="{{ site.baseurl }}/ppp-crisis-7-evolution/">Final Chapter: Evolution</a></span></td></tr>
  </tbody>
</table>
</section>
</div>
</div>
