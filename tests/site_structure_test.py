from html.parser import HTMLParser
import html
from pathlib import Path
import json
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
# The visitor's path (lumnik-site spec 2026-10-25): understand on the home, see a replayed
# scenario, try lumnik Open. The same skeleton as lumnik.fr, composed in English.
PAGES = ("index.html", "product.html", "try.html", "editions.html", "architecture.html", "why.html", "contact.html")
ALL_PAGES = PAGES + ("legal.html",)
TARGET_NAV = (
    ("Product", "product.html"),
    ("Scenarios", "scenarios/"),
    ("Security", "architecture.html"),
    ("Editions", "editions.html"),
    ("Docs", "https://docs.lumnik.io"),
    ("Try it", "try.html"),
)
# GitHub Pages cannot redirect server-side: each retired page is a small relay. The fragments
# listed are the ones its target still answers, so an old bookmark lands on its section.
RELAYS = {
    "freeze.html": ("why.html", ("problem",)),
    "thaw.html": ("index.html", ("how", "facts", "meaning", "time")),
    "motion.html": ("scenarios/", ()),
}
# On the scenario pages too: claims this site once made and could not hold.
SITE_FORBIDDEN = (
    "real-time",
    "real time",
    "zero-risk",
    "forever",
    "cites its sources",
    "EU cloud",
    "walkthrough",
    "exists today",
    "cannot be erased",
)
# On the site's own pages only: the virtue words, an invented payload and conversation, a
# maturity copied away from its single source, and every offer of a demo — there is none for
# now; the visitor installs lumnik Open alone.
PAGE_FORBIDDEN = SITE_FORBIDDEN + (
    "honest",
    "zero risk",
    "cite their sources",
    "Book a",
    "quote_unmoved",
    "nobody outside",
    "proxy",
    "a demo",
    "Request a",
    # "Dated" reads as outdated in English.
    "Dated memory",
    # Transformers repair a file export; a table or an API is read as it is (docs/wow.md).
    "repairs and merges",
)
HOME_SECTIONS = ("situations", "how", "try", "trust")
# One replayed scenario per kind of problem; each card shows the title the catalogue serves.
FEATURED = (
    "dirty-order-statuses",
    "entity-resolution",
    "export-that-lies",
    "orders-where-they-sleep",
    "zombie-cmms",
    "purchasing-ask-abstains",
)
HERO_H1 = "<h1>Your software stays put.<br>Your data <em>gets back to work</em>.</h1>"
# The demo desk's P-1008 as lumnik fuses it (docs/entities.md, lumnik monorepo): the ERP and the
# CRM agree on the name, disagree on the city, and only the CRM has the email.
P1008 = ("P-1008", "Filtration Lyon 1008", "Lyon", "Villeurbanne", "GOLD", "contact@filtration-lyon.example")
# The two commands and the result line of docs/deploy.md (lumnik monorepo), as up.sh prints them.
CLONE = "git clone https://github.com/icreated/lumnik-open.git && cd lumnik-open"
UP = "./deploy/selfhost/up.sh --build"
HEALTHY = "==> hub is healthy"
DOCS = "https://docs.lumnik.io/"
CATALOGUE = {e["slug"]: e for e in json.loads((ROOT / "scenarios" / "index.json").read_text(encoding="utf-8"))["scenarios"]}


class SitePage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.buttons = []
        self.menu_lists = []
        self.current_links = []
        self.title_parts = []
        self.canonical = ""
        self.description = ""
        self._inside_title = False
        self.h1_count = 0
        self.title_count = 0
        self.canonical_count = 0
        self.description_count = 0
        self.open_graph = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if tag == "a" and attrs.get("aria-current") == "page":
            self.current_links.append(attrs.get("href", ""))
        if tag == "button":
            self.buttons.append(attrs)
        if tag == "ul" and attrs.get("id") == "menu-principal":
            self.menu_lists.append(attrs)
        if tag == "title":
            self._inside_title = True
            self.title_count += 1
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href", "")
            self.canonical_count += 1
        if tag == "meta" and attrs.get("name") == "description":
            self.description = attrs.get("content", "")
            self.description_count += 1
        if tag == "meta" and attrs.get("property", "").startswith("og:"):
            self.open_graph[attrs["property"]] = attrs.get("content", "")
        if tag == "h1":
            self.h1_count += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._inside_title = False

    def handle_data(self, data):
        if self._inside_title:
            self.title_parts.append(data)


def load_page(name):
    page = SitePage()
    page.feed((ROOT / name).read_text(encoding="utf-8"))
    return page


def text_of(name):
    return (ROOT / name).read_text(encoding="utf-8")


def between(text, start, end):
    head, sep, rest = text.partition(start)
    if not sep:
        raise AssertionError(f"marker not found: {start}")
    body, sep, _ = rest.partition(end)
    if not sep:
        raise AssertionError(f"marker not found: {end}")
    return body


def section(name, section_id):
    return between(text_of(name), f'id="{section_id}"', "</section>")


def visible(fragment, sep=""):
    """The text a reader sees: tags dropped (or replaced by `sep`), entities decoded."""
    return html.unescape(re.sub(r"<[^>]+>", sep, fragment))


def resolves(source, href):
    """A local href names a file, or a directory GitHub Pages serves through its index.html."""
    target = (ROOT / source).parent / href.partition("#")[0]
    return target.is_file() or (target / "index.html").is_file()


class SiteStructureTest(unittest.TestCase):
    def test_expected_pages_and_relays_exist(self):
        for name in ALL_PAGES + tuple(RELAYS):
            with self.subTest(name=name):
                self.assertTrue((ROOT / name).is_file())

    def test_every_page_exposes_the_global_navigation_in_order(self):
        for name in ALL_PAGES:
            menu = between(text_of(name), '<ul id="menu-principal">', "</ul>")
            items = [(label, href) for href, label in re.findall(r'<a\b[^>]*\bhref="([^"]+)"[^>]*>([^<]+)</a>', menu)]
            with self.subTest(name=name):
                self.assertEqual(list(TARGET_NAV), items)

    def test_the_light_pill_is_the_try_link(self):
        for name in ALL_PAGES:
            menu = between(text_of(name), '<ul id="menu-principal">', "</ul>")
            pills = re.findall(r'<a class="btn btn-lumiere nav-contact" href="([^"]+)"', menu)
            with self.subTest(name=name):
                self.assertEqual(["try.html"], pills)

    def test_mobile_menu_contract_is_present(self):
        for name in ALL_PAGES:
            page = load_page(name)
            menu_buttons = [b for b in page.buttons if b.get("aria-controls") == "menu-principal"]
            with self.subTest(name=name):
                self.assertEqual(1, len(menu_buttons))
                self.assertEqual("false", menu_buttons[0].get("aria-expanded"))
                self.assertEqual(1, len(page.menu_lists))

    def test_mobile_menu_script_supports_keyboard_close(self):
        script = text_of("site.js")
        self.assertIn('event.key === "Escape"', script)
        self.assertIn('setAttribute("aria-expanded"', script)

    def test_each_page_marks_its_own_link_as_current(self):
        current = {
            "index.html": ["index.html"],
            "product.html": ["product.html"],
            "try.html": ["try.html"],
            "editions.html": ["editions.html"],
            "architecture.html": ["architecture.html"],
            "why.html": [],
            "contact.html": [],
            "legal.html": [],
        }
        for name, expected in current.items():
            with self.subTest(name=name):
                self.assertEqual(expected, load_page(name).current_links)

    def test_every_page_has_unique_metadata(self):
        titles, descriptions = [], []
        for name in PAGES:
            page = load_page(name)
            title = "".join(page.title_parts).strip()
            with self.subTest(name=name):
                self.assertEqual(1, page.title_count)
                self.assertTrue(title)
                self.assertEqual(1, page.description_count)
                self.assertTrue(page.description.strip())
                self.assertEqual(title, page.open_graph.get("og:title"))
                # The meta description is written for a search result, the Open Graph one for
                # a social card: they may differ.
                self.assertTrue(page.open_graph.get("og:description", "").strip())
                self.assertEqual(page.canonical, page.open_graph.get("og:url"))
            titles.append(title)
            descriptions.append(page.description)
        self.assertEqual(len(PAGES), len(set(titles)))
        self.assertEqual(len(PAGES), len(set(descriptions)))

    def test_every_page_has_its_canonical_url(self):
        for name in PAGES:
            expected = "https://lumnik.io/" + ("" if name == "index.html" else name)
            page = load_page(name)
            with self.subTest(name=name):
                self.assertEqual(1, page.canonical_count)
                self.assertEqual(expected, page.canonical)

    def test_every_page_has_one_h1_and_a_working_skip_link(self):
        for name in ALL_PAGES:
            page = load_page(name)
            with self.subTest(name=name):
                self.assertEqual(1, page.h1_count)
                self.assertIn("contenu", page.ids)
                self.assertIn("#contenu", page.links)

    def test_local_links_and_fragments_resolve(self):
        for name in ALL_PAGES:
            for href in load_page(name).links:
                if href.startswith(("http://", "https://", "mailto:")):
                    continue
                target, _, fragment = href.partition("#")
                target = target or name
                with self.subTest(name=name, href=href):
                    self.assertTrue(resolves(name, target))
                    if fragment:
                        self.assertIn(fragment, load_page(target).ids)

    def test_no_page_links_a_relay(self):
        for name in ALL_PAGES:
            for href in load_page(name).links:
                with self.subTest(name=name, href=href):
                    self.assertNotIn(href.partition("#")[0], RELAYS)

    def test_only_the_homepage_announces_language_alternates(self):
        home = text_of("index.html")
        for lang in ('hreflang="en"', 'hreflang="fr"', 'hreflang="x-default"'):
            self.assertIn(lang, home)
        for name in ALL_PAGES[1:]:
            with self.subTest(name=name):
                self.assertNotIn("hreflang=", text_of(name))

    def test_every_footer_leads_to_the_scenarios_the_try_page_and_the_why(self):
        for name in ALL_PAGES:
            footer = between(text_of(name), "<footer>", "</footer>")
            for href in ("scenarios/", "try.html", "why.html", "contact.html", "legal.html"):
                with self.subTest(name=name, href=href):
                    self.assertIn(f'href="{href}"', footer)

    def test_fragment_destinations_clear_the_sticky_navigation(self):
        """Anchor geometry is one calculation, not three independent numbers.

        A fragment inside a .reveal is scrolled to while the reveal still holds its content
        down; the class lands a moment later and lifts everything. Without reserving that lift
        in the scroll-margin, the heading rises under the sticky bar.
        """
        styles = text_of("styles.css")
        self.assertIn("--nav-h: 64px;", styles)
        self.assertIn("--anchor-gap: 20px;", styles)
        self.assertIn("--reveal-lift: 30px;", styles)
        self.assertIn("[id] { scroll-margin-top: calc(var(--nav-h) + var(--anchor-gap)); }", styles)
        self.assertIn(
            ".reveal [id] { scroll-margin-top: "
            "calc(var(--nav-h) + var(--anchor-gap) + var(--reveal-lift)); }",
            styles,
        )
        self.assertIn("height: var(--nav-h);", styles)
        self.assertIn("transform: translateY(var(--reveal-lift));", styles)
        reduced = styles.split("@media (prefers-reduced-motion: reduce) {", 1)[1]
        self.assertIn(":root { --reveal-lift: 0px; }", reduced)

    def test_the_pill_keeps_dark_text_on_its_own_page(self):
        """`nav a[aria-current="page"]` paints the light yellow and outranks `nav .nav-contact`
        on specificity: on its own page the pill would read yellow on yellow. The pill rule,
        after the current-page one, keeps its ink dark."""
        styles = text_of("styles.css")
        self.assertIn('nav .nav-contact,\nnav a.nav-contact[aria-current="page"] { color: var(--nuit); }', styles)
        self.assertLess(
            styles.index('nav a[aria-current="page"] {'),
            styles.index('nav a.nav-contact[aria-current="page"]'),
        )

    def test_the_copy_avoids_the_ruled_out_wordings(self):
        for name in ALL_PAGES:
            page_text = text_of(name)
            for word in PAGE_FORBIDDEN:
                with self.subTest(name=name, word=word):
                    self.assertNotIn(word, page_text)


    def test_the_directory_is_sold_with_enterprise_only(self):
        """The identity directory is an Enterprise promise on the editions page; a "Pro adds" list
        that also names it would leave a buyer asking which tier to choose."""
        self.assertIn("directory", between(text_of("editions.html"), "<h3>Enterprise</h3>", "</ul>"))
        for name, part in (("index.html", section("index.html", "try")), ("try.html", text_of("try.html"))):
            with self.subTest(name=name):
                self.assertNotIn("directory", part)


class HomepageTest(unittest.TestCase):
    def home(self):
        return text_of("index.html")

    def hero(self):
        return between(self.home(), '<header class="heros">', "</header>")

    def test_the_sections_follow_the_journey(self):
        after_hero = self.home().split("</header>", 1)[1]
        self.assertEqual(list(HOME_SECTIONS), re.findall(r'<section[^>]*\bid="([^"]+)"', after_hero))

    def test_the_hero_says_why_and_opens_both_doors(self):
        hero = self.hero()
        self.assertIn(HERO_H1, hero)
        ctas = between(hero, '<div class="heros-ctas">', "</div>")
        self.assertIn('href="scenarios/"', ctas)
        self.assertIn('href="try.html"', ctas)

    def test_homepage_hero_has_the_three_slide_accessible_carousel(self):
        carousel = between(self.hero(), '<div class="heros-carrousel" data-carousel', '<!-- carousel:end -->')
        figures = re.findall(r'<figure\b([^>]*)data-carousel-slide([^>]*)>(.*?)</figure>', carousel, re.S)
        self.assertEqual(3, len(figures))

        images = re.findall(r'<img\b[^>]*>', carousel)
        self.assertEqual([
            "images/en/slide-01-business-domain.png",
            "images/en/slide-02-declarative-plumbing.png",
            "images/en/slide-03-many-ways-out.png",
        ], [re.search(r'src="([^"]+)"', image).group(1) for image in images])
        self.assertNotIn('loading="lazy"', images[0])
        self.assertIn('fetchpriority="high"', images[0])
        self.assertEqual(2, sum('loading="lazy"' in image for image in images))
        self.assertEqual(["1672", "1671", "1672"], [re.search(r'width="(\d+)"', image).group(1) for image in images])
        self.assertTrue(all('height="941"' in image for image in images))
        self.assertTrue(all(re.search(r'alt="[^"]{40,}"', image) for image in images))
        self.assertEqual(3, carousel.count("<figcaption>"))

        self.assertEqual(1, len(re.findall(r'<button\b[^>]*data-carousel-prev', carousel)))
        self.assertEqual(1, len(re.findall(r'<button\b[^>]*data-carousel-next', carousel)))
        self.assertEqual(3, len(re.findall(r'<button\b[^>]*data-carousel-dot', carousel)))
        self.assertRegex(carousel, r'<p\b[^>]*aria-live="polite"[^>]*data-carousel-status')

    def test_carousel_first_slide_is_the_no_javascript_fallback(self):
        carousel = between(self.hero(), '<div class="heros-carrousel" data-carousel', '<!-- carousel:end -->')
        figures = re.findall(r'<figure\b([^>]*)data-carousel-slide([^>]*)>', carousel)
        self.assertEqual(3, len(figures))
        attributes = [before + after for before, after in figures]
        self.assertNotRegex(attributes[0], r'\bhidden\b')
        self.assertTrue(all(re.search(r'\bhidden\b', attrs) for attrs in attributes[1:]))
        opening = self.hero().split('<div class="heros-carrousel" data-carousel', 1)[1].split(">", 1)[0]
        self.assertIn(' role="region"', opening)
        self.assertIn(' aria-roledescription="carousel"', opening)

        styles = text_of("styles.css")
        controls = between(styles, ".heros-carrousel-commandes {", "}")
        ready_controls = between(styles,
                                 ".heros-carrousel[data-carousel-ready] .heros-carrousel-commandes {", "}")
        self.assertIn("display: none", controls)
        self.assertIn("display: flex", ready_controls)

    def test_the_featured_scenarios_are_published_and_titled_as_served(self):
        cards = dict(re.findall(r'<a class="porte scenario" href="scenarios/([a-z0-9-]+)/">(.*?)</a>',
                                section("index.html", "situations"), re.S))
        self.assertEqual(sorted(FEATURED), sorted(cards))
        for slug in FEATURED:
            card, served = cards[slug], CATALOGUE[slug]
            with self.subTest(slug=slug):
                self.assertTrue(resolves("index.html", f"scenarios/{slug}/"))
                self.assertEqual(served["title"], visible(between(card, "<h3>", "</h3>")))
                self.assertIn(f'<span class="edition">{served["edition"].capitalize()}</span>', card)

    def test_the_situations_lead_to_the_whole_catalogue(self):
        self.assertIn('<a class="btn btn-givre" href="scenarios/">', section("index.html", "situations"))

    def test_the_repair_move_is_scoped_to_an_export(self):
        repair = between(section("index.html", "how"), 'id="meaning"', "</div>")
        self.assertIn("export", repair)

    def test_the_five_moves_answer_the_old_thaw_fragments(self):
        how = section("index.html", "how")
        for verb in ("Read", "Repair", "Merge", "Watch", "Serve"):
            with self.subTest(verb=verb):
                self.assertIn(f"<h3>{verb}</h3>", how)
        for fragment in ("facts", "meaning", "time"):
            with self.subTest(fragment=fragment):
                self.assertIn(f'id="{fragment}"', how)

    def test_the_no_write_promise_names_the_software_not_the_premises(self):
        """lumnik writes into its own PostgreSQL, installed on the client's machines: a promise of
        no write on the premises would contradict "installed on your machines". It is about the
        client's software."""
        heading = visible(between(section("index.html", "how"), "<h2>", "</h2>"))
        self.assertNotIn("on your side", heading)
        self.assertIn("to your software", heading)

    def test_the_try_section_shows_the_real_install(self):
        try_section = visible(section("index.html", "try"))
        for line in (CLONE, UP, HEALTHY):
            with self.subTest(line=line):
                self.assertIn(line, try_section)
        self.assertIn('href="try.html"', section("index.html", "try"))

    def test_trust_links_to_its_sources_and_opens_three_doors(self):
        trust = section("index.html", "trust")
        for href in (DOCS + "security/", DOCS + "where-lumnik-stands/", DOCS + "integration-as-code/",
                     "https://github.com/icreated/lumnik-open", "scenarios/", "architecture.html"):
            with self.subTest(href=href):
                self.assertIn(f'href="{href}"', trust)


class TryPageTest(unittest.TestCase):
    def test_the_try_page_walks_the_real_install(self):
        page = text_of("try.html")
        for line in (CLONE, UP, HEALTHY):
            with self.subTest(line=line):
                self.assertIn(line, visible(page))
        for href in ("https://github.com/icreated/lumnik-open/releases/latest",
                     DOCS + "quickstart/prerequisites/", DOCS + "quickstart/installer/", DOCS + "wow/",
                     "scenarios/", "editions.html"):
            with self.subTest(href=href):
                self.assertIn(f'href="{href}"', page)

    def test_the_try_page_asks_for_nothing(self):
        self.assertNotIn("<form", text_of("try.html"))


class ProductPageTest(unittest.TestCase):
    def test_the_case_then_the_decision_then_the_list_and_the_comparison_last(self):
        self.assertEqual(["produit", "how", "schema-hub", "decide", "measure", "check", "frame", "capabilities", "compare"],
                         re.findall(r'<section[^>]*\bid="([^"]+)"', text_of("product.html")))

    def test_the_first_screen_shows_the_case_its_replay_and_the_way_to_the_list(self):
        first = section("product.html", "produit")
        for part in ("images/en/app-case-batch.jpg", 'href="scenarios/lab-validates-quality-holds/"', 'href="#capabilities"'):
            with self.subTest(part=part):
                self.assertIn(part, first)

    def test_the_software_opens_a_case_and_the_team_decides(self):
        """"A decision opens" reads as if the software settled the matter."""
        self.assertNotIn("decision opens", text_of("product.html"))
        self.assertIn("The team decides what happens next", section("product.html", "decide"))

    def test_every_capability_names_its_edition(self):
        items = re.findall(r"<li>(.*?)</li>", section("product.html", "capabilities"), re.S)
        self.assertGreater(len(items), 30)
        for item in items:
            with self.subTest(item=visible(item)):
                self.assertRegex(item, r'<span class="edition(?: edition-pro)?">(?:Open|Pro|Enterprise)</span>$')

    def test_the_directory_and_kubernetes_stay_with_enterprise(self):
        """As on the editions page: one capability, one tier."""
        for name in ("Identity directory", "Kubernetes"):
            row = next(i for i in re.findall(r"<li>(.*?)</li>", section("product.html", "capabilities"), re.S) if name in i)
            with self.subTest(name=name):
                self.assertIn(">Enterprise</span>", row)

    def test_the_comparison_links_its_sources_and_says_it_is_not_affiliated(self):
        compare = section("product.html", "compare")
        for host in ("https://www.palantir.com/docs/", "https://learn.microsoft.com/"):
            with self.subTest(host=host):
                self.assertIn(f'href="{host}', compare)
        self.assertIn("trademarks of their owners", compare)


class EditionsPageTest(unittest.TestCase):
    def test_three_tiers_that_lead_to_try_or_to_contact(self):
        page = text_of("editions.html")
        self.assertEqual(3, page.count('<div class="tier'))
        hub = re.search(r'<div class="tier">(.*?)<div class="tier pro">', page, re.S).group(1)
        self.assertIn('href="try.html"', hub)
        self.assertIn('href="contact.html"', page)


class ContactPageTest(unittest.TestCase):
    def test_the_form_still_posts_where_it_did(self):
        page = text_of("contact.html")
        self.assertIn('action="https://formspree.io/f/xqpzpwow"', page)
        self.assertIn('<input type="hidden" name="objet" value="Contact lumnik.io">', page)


class SecurityPageTest(unittest.TestCase):
    def test_the_guarantees_an_it_team_can_check(self):
        page = text_of("architecture.html")
        self.assertIn('class="garanties"', page)
        # The application cannot rewrite the audit trail, and a retention purge trims it: the
        # page says both (the old "cannot be erased" was false).
        self.assertIn("365 days", page)
        for href in (DOCS + "security/", DOCS + "reversibility/", DOCS + "where-lumnik-stands/",
                     "https://github.com/icreated/lumnik-open"):
            with self.subTest(href=href):
                self.assertIn(f'href="{href}"', page)


class DiscoveryTest(unittest.TestCase):
    def test_the_sitemap_exposes_every_public_entry_page_and_no_relay(self):
        root = ET.parse(ROOT / "sitemap.xml").getroot()
        namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = {node.text for node in root.findall("sm:url/sm:loc", namespace)}
        expected = {"https://lumnik.io/", "https://lumnik.io/scenarios/"}
        expected.update(f"https://lumnik.io/{page}" for page in ALL_PAGES if page != "index.html")
        # The publish writes one entry per scenario page the site serves (lumnik-scenario publish_site).
        served = json.loads((ROOT / "scenarios" / "index.json").read_text(encoding="utf-8"))["scenarios"]
        expected.update(f"https://lumnik.io/scenarios/{e['slug']}/" for e in served)
        self.assertEqual(expected, urls)
        self.assertTrue(all(f"https://lumnik.io/{relay}" not in urls for relay in RELAYS))

    def test_robots_announces_the_sitemap(self):
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Sitemap: https://lumnik.io/sitemap.xml", robots.splitlines())


class RelayTest(unittest.TestCase):
    def test_each_relay_sends_its_visitor_on_with_the_fragment(self):
        for old, (target, _) in RELAYS.items():
            text = text_of(old)
            canonical = "https://lumnik.io/" + ("" if target == "index.html" else target)
            with self.subTest(old=old):
                self.assertIn(f'<meta http-equiv="refresh" content="0; url={target}">', text)
                self.assertIn(f'<link rel="canonical" href="{canonical}">', text)
                self.assertIn('<meta name="robots" content="noindex">', text)
                self.assertIn(f'location.replace("{target}" + location.hash)', text)
                self.assertIn(f'href="{target}"', text)
                self.assertTrue(resolves(old, target))

    def test_every_kept_fragment_lands_on_its_section(self):
        for old, (target, anchors) in RELAYS.items():
            for anchor in anchors:
                with self.subTest(old=f"{old}#{anchor}"):
                    self.assertIn(anchor, load_page(target).ids)


# --- scenarios/: replayed scenarios, a publication artefact of lumnik-scenario -------------------
#
# Written only by lumnik-scenario's tools/scenario-site/publish.sh; the site checks what it serves.

SCENARIO_PAGES = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "scenarios").rglob("*.html"))


class ScenarioPagesTest(unittest.TestCase):
    def test_every_published_scenario_has_its_page(self):
        for slug in CATALOGUE:
            with self.subTest(slug=slug):
                self.assertIn(f"scenarios/{slug}/index.html", SCENARIO_PAGES)

    def test_local_links_resolve(self):
        for name in SCENARIO_PAGES:
            hrefs = load_page(name).links + re.findall(r'<(?:script|link)[^>]+(?:src|href)="([^"]+)"', text_of(name))
            for href in hrefs:
                if href.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                with self.subTest(name=name, href=href):
                    self.assertTrue(resolves(name, href))

    def test_the_copy_avoids_the_claims_this_site_could_not_hold(self):
        for name in SCENARIO_PAGES:
            # The page template names its first tab "Walkthrough": a label, not a claim. The word stays
            # forbidden everywhere else on the page.
            html = re.sub(r'<button[^>]*\bid="walkthrough-tab"[^>]*>Walkthrough</button>', "", text_of(name))
            text = visible(html, " ").lower()
            for word in SITE_FORBIDDEN:
                with self.subTest(name=name, word=word):
                    self.assertNotIn(word.lower(), text)



class SchemasTest(unittest.TestCase):
    """A schema lumnik publishes is served at its own $id: a tool that follows the id finds the file. Each one is the
    lumnik hub's file byte for byte; the hub's release lanes compare the served copy with it."""

    def test_the_lux_schema_is_served(self):
        self.assertTrue((ROOT / "schemas" / "lux-v1.schema.json").is_file())

    def test_each_schema_names_its_own_address(self):
        for path in sorted((ROOT / "schemas").glob("*.json")):
            with self.subTest(schema=path.name):
                schema = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(schema.get("$id"), f"https://lumnik.io/schemas/{path.name}")

if __name__ == "__main__":
    unittest.main()
