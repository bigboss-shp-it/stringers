"""Regression tests for the Open-source Design Skills track (references/design-skills.md). Standard library only."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'stringers')
TRACK = os.path.join(SKILL, 'references', 'design-skills.md')

CARDS_URL = 'https://stringers.io/skills/data/skills-cards.tar.gz'
BASE_ZH = 'https://stringers.io/skills/'
BASE_EN = 'https://stringers.io/en/skills/'


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding='utf-8') as f:
        return f.read()


def link_script():
    """The python3 heredoc in design-skills.md that verifies slugs and prints the ?pick= link."""
    return re.search(r"python3 - <<'PY'\n(.*?)\nPY\n", read('skills', 'stringers', 'references', 'design-skills.md'), re.S).group(1)


def run_link_script(script, cards=('alpha', 'beta')):
    with tempfile.TemporaryDirectory() as d:
        os.mkdir(os.path.join(d, 'cards'))
        for slug in cards:
            with open(os.path.join(d, 'cards', slug + '.md'), 'w', encoding='utf-8') as f:
                f.write('# ' + slug + '\n')
        return subprocess.run([sys.executable, '-'], input=script, capture_output=True, text=True, cwd=d)


def fill(script, lang='zh', pick='alpha,beta', reasons=('理由 A：「引号」& 100% #1', 'reason B / with spaces?'), tags='Next.js 15,React 19'):
    script = re.sub(r'^LANG = .*$', lambda m: 'LANG = %r' % lang, script, flags=re.M)
    script = re.sub(r'^P = .*$', lambda m: 'P = %r' % pick, script, flags=re.M)
    script = re.sub(r'^W = \[.*?^\]', lambda m: 'W = %r' % list(reasons), script, flags=re.M | re.S)
    return re.sub(r'^TAGS = .*$', lambda m: 'TAGS = %r' % tags, script, flags=re.M)


class TestDesignSkillsTrackDoc(unittest.TestCase):
    def setUp(self):
        self.text = read('skills', 'stringers', 'references', 'design-skills.md')

    def test_uses_the_production_data_and_board_urls(self):
        self.assertIn('curl -fsSL ' + CARDS_URL, self.text)
        self.assertIn('"%s"' % BASE_ZH, self.text)
        self.assertIn('"%s"' % BASE_EN, self.text)

    def test_no_temporary_demo_paths_ship_in_the_skill_or_readmes(self):
        files = [os.path.join(dp, n) for dp, _d, names in os.walk(SKILL) for n in names if n.endswith('.md')]
        files += [os.path.join(ROOT, 'README.md'), os.path.join(ROOT, 'README.zh-CN.md')]
        for path in files:
            with open(path, encoding='utf-8') as f:
                text = f.read()
            self.assertNotIn('/demo/', text, path)
            self.assertNotIn('beta-skills', text, path)

    def test_every_stringers_url_in_the_track_is_a_production_skills_url(self):
        urls = set(re.findall(r'https://stringers\.io[^\s`"<>)]*', self.text))
        self.assertTrue(urls)
        for url in urls:
            self.assertTrue(url.startswith((BASE_ZH, BASE_EN)), url)

    def test_keeps_the_verified_behaviors(self):
        for needle in (
            'Reply in the language the user wrote in',       # language follows the user
            "'^- Keywords:.*(",                              # recall greps the Keywords line only
            'index.tsv',                                     # joined against the tier-sorted master table
            'with the Read tool',                            # 10-15 cards read in full
            '`Stack`', '`License`', '`Flags`', '`## Avoid`',  # the four checks
            'never pad',                                     # no hard-coded count
            'os.path.isfile(f"cards/{x}.md")',               # slug existence check before the link
            'excluded.md',
            '**Do not run** `npx skills add`',               # advisor only
            '**do not modify** any file in the user\'s project',
        ):
            self.assertIn(needle, self.text, needle)
        self.assertRegex(self.text, r'10–15 Read calls')
        self.assertNotRegex(self.text, r'(?i)\b(pick|recommend|shortlist)\s+(exactly\s+)?6–8\b')


class TestDesignSkillsLinkScript(unittest.TestCase):
    def setUp(self):
        self.script = link_script()

    def parse(self, out):
        self.assertEqual(out.returncode, 0, out.stderr)
        url = out.stdout.strip()
        self.assertEqual(len(url.splitlines()), 1)
        return url, urllib.parse.parse_qs(urllib.parse.urlsplit(url).query, strict_parsing=True)

    def test_chinese_link_round_trips_every_field(self):
        reasons = ('理由 A：「引号」& 100% #1', 'reason B / with spaces?')
        url, qs = self.parse(run_link_script(fill(self.script, reasons=reasons)))
        self.assertTrue(url.startswith(BASE_ZH + '?pick=alpha,beta&q='), url)
        self.assertEqual(qs['pick'], ['alpha,beta'])
        self.assertEqual(qs['w'][0].split('|'), list(reasons))
        self.assertEqual(qs['tags'], ['Next.js 15,React 19'])
        self.assertTrue(qs['q'][0] and qs['s'][0])
        self.assertRegex(url.split('?', 1)[1], r'^[A-Za-z0-9%&=,._~-]+$')  # everything else is percent-encoded
        self.assertNotIn('lang=', url)

    def test_english_link_uses_the_en_board(self):
        url, _qs = self.parse(run_link_script(fill(self.script, lang='en')))
        self.assertTrue(url.startswith(BASE_EN + '?pick=alpha,beta&q='), url)

    def test_empty_tags_are_omitted(self):
        url, qs = self.parse(run_link_script(fill(self.script, tags='')))
        self.assertNotIn('tags', qs)

    def test_unknown_slug_prints_no_link(self):
        out = run_link_script(fill(self.script, pick='alpha,made-up-skill'))
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("MISSING: ['made-up-skill']", out.stderr)
        self.assertEqual(out.stdout, '')

    def test_reason_count_must_match_slug_count(self):
        out = run_link_script(fill(self.script, reasons=('only one',)))
        self.assertNotEqual(out.returncode, 0)
        self.assertEqual(out.stdout, '')

    def test_pipe_in_a_reason_is_rejected(self):
        out = run_link_script(fill(self.script, reasons=('a | b', 'c')))
        self.assertNotEqual(out.returncode, 0)
        self.assertEqual(out.stdout, '')


class TestSkillRouting(unittest.TestCase):
    def setUp(self):
        self.skill = read('skills', 'stringers', 'SKILL.md')
        self.desc = re.search(r'^description: "(.*)"$', self.skill, re.M).group(1)

    def test_routing_links_resolve_and_every_track_is_routed(self):
        linked = set(re.findall(r'\]\((references/[^)#]+\.md)\)', self.skill))
        for rel in linked:
            self.assertTrue(os.path.isfile(os.path.join(SKILL, rel)), rel)
        tracks = {'design', 'motion', 'flows', 'ads', 'aso', 'market', 'preflight', 'design-skills', 'research'}
        self.assertEqual({'references/%s.md' % t for t in tracks}, linked)

    def test_skill_says_nine_tracks_everywhere(self):
        self.assertIn('All nine tracks', self.skill)
        self.assertNotRegex(self.skill, r'(?i)\b(seven|7|eight|8) tracks\b')

    def test_description_triggers_the_design_skills_track(self):
        # The description stays lean (see test_audit_fixes): one English phrase and one Chinese anchor per
        # track. The full synonym list lives in the routing row, which is only read after the skill loads.
        self.assertIn('finding/comparing open-source design Skills', self.desc)
        self.assertIn('807 tested', self.desc)
        self.assertIn('挑设计 Skill', self.desc)
        row = next(line for line in self.skill.splitlines() if '(references/design-skills.md)' in line)
        for trigger in ('找 / 挑 / 筛 / 配设计 Skill', '开源设计 Skill', '看设计 Skill 对比'):
            self.assertIn(trigger, row)

    def test_routing_row_separates_design_from_design_skills(self):
        row = next(line for line in self.skill.splitlines() if '(references/design-skills.md)' in line)
        self.assertIn(BASE_ZH, row)
        self.assertIn(BASE_EN, row)
        self.assertIn('`design.md`', row)
        self.assertIn('never installs', row)

    def test_description_triggers_the_research_track(self):
        for trigger in ('niches', 'net margin', 'pricing', '指南'):
            self.assertIn(trigger, self.desc)
        row = next(line for line in self.skill.splitlines() if '(references/research.md)' in line)
        for trigger in ('实战指南', '研报', '付费墙放第几步', '净利率', '买断还是订阅', '赛道可行性', '冷启动'):
            self.assertIn(trigger, row)

    def test_description_names_every_track_and_the_restraint_rule(self):
        for anchor in ('designing or redesigning app screens', '60fps motion', 'paywalls/onboarding', 'TikTok promo videos',
                       'store screenshots', 'competitor revenue', 'App Review rejections',
                       'EVEN IF they never mention Stringers', 'Skip routine code edits'):
            self.assertIn(anchor, self.desc)

    def test_routing_row_separates_research_from_live_market_data(self):
        rows = self.skill.splitlines()
        research = next(i for i, line in enumerate(rows) if '(references/research.md)' in line)
        market = next(i for i, line in enumerate(rows) if '(references/market.md)' in line)
        self.assertLess(research, market)                       # evidence first, live lookups second
        self.assertIn('scripts/research.py grep', rows[research])
        self.assertIn('54 bilingual **Stringers Playbooks**', rows[research])
        self.assertIn('https://stringers.io/playbooks/', rows[research])
        self.assertIn('https://stringers.io/en/playbooks/', rows[research])
        self.assertNotIn('stringers.io/research/', self.skill)   # retired: now redirects to /playbooks/
        self.assertIn('`market.md`', rows[research])
        self.assertIn('`research.md` first', rows[market])

    def test_frontmatter_version_is_semver(self):
        self.assertRegex(self.skill, r'(?m)^version: \d+\.\d+\.\d+$')


class TestPublicDocsAndManifests(unittest.TestCase):
    def test_readmes_list_the_track_with_the_matching_language_link(self):
        for name, base in (('README.md', BASE_EN), ('README.zh-CN.md', BASE_ZH)):
            text = read(name)
            self.assertIn('(skills/stringers/references/design-skills.md)', text, name)
            self.assertIn('(%s)' % base, text, name)
            self.assertNotRegex(text, r'(?i)\b[78][ _](pillars|tracks)\b', name)
            self.assertIn('(skills/stringers/references/research.md)', text, name)
            self.assertIn('(%s)' % base.replace('/skills/', '/playbooks/'), text, name)
            self.assertNotIn('stringers.io/research/', text, name)
            self.assertNotRegex(text, r'\b84\b', name)

    def test_plugin_and_marketplace_versions_match(self):
        plugin = json.loads(read('.claude-plugin', 'plugin.json'))
        market = json.loads(read('.claude-plugin', 'marketplace.json'))
        self.assertRegex(plugin['version'], r'^\d+\.\d+\.\d+$')
        self.assertEqual(plugin['version'], market['plugins'][0]['version'])
        self.assertIn('design Skills', plugin['description'])
        self.assertIn('design Skills', market['plugins'][0]['description'])


if __name__ == '__main__':
    unittest.main()
