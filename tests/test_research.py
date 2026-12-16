"""Regression tests for the Empirical Research Reports track (references/research.md + scripts/research.py).

Standard library only and fully offline: every run points the script at an unreachable base URL and a
temporary cache directory seeded with a small fixture index and report.
"""
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'stringers')
SCRIPT = os.path.join(SKILL, 'scripts', 'research.py')
UNREACHABLE = 'http://127.0.0.1:9'

HEADER = ['rank', 'slug', 'cat', 'cat_en', 'sub', 'sub_en', 'published_at', 'card_title', 'card_title_en',
          'card_insight', 'card_insight_en', 'card_source', 'card_source_en', 'zh_url', 'en_url', 'zh_md',
          'en_md', 'cover', 'description']
REPORTS = [
    ('app-subscription-pricing', '变现与付费墙', 'Pricing & Paywalls', '', '',
     '订阅 App 该卖周卡、年卡还是买断？', 'Should Your App Sell Weekly, Annual, or Lifetime Plans?',
     '订阅 App 周卡、年卡、终身买断怎么定价？年卡是主力，周卡最招差评。｜周订阅 年订阅 买断 ｜ weekly annual lifetime subscription pricing tiers'),
    ('hard-paywall-vs-freemium', '变现与付费墙', 'Pricing & Paywalls', '', '',
     '硬付费墙真能多赚 8 倍吗？', 'Do Hard Paywalls Really Make 8× More Money?',
     '硬付费墙还是免费增值、真能多赚 8 倍吗？同收入档仅 1.03 倍。｜硬付费墙 免费增值 ｜ hard paywall vs freemium conversion more downloads'),
    ('case-study-quittr-habit-hard-paywall', '风口与标杆', 'Pulse & Cases', '', '',
     '长问卷硬付费墙，真能月入百万吗？', 'Can a Long Quiz and Hard Paywall Hit $1M a Month?',
     '戒瘾 App 靠长问卷真能月入百万吗？｜案例拆解 长问卷 ｜ case study Quittr long quiz onboarding funnel'),
    ('vertical-fitness-diet-calorie', '垂直赛道', 'Verticals', '健康与生活', 'Health & Wellness',
     '拍照算热量 App 现在进场晚了吗？', 'Is It Too Late to Launch an AI Calorie Scanner App?',
     'AI 拍照算热量 App 现在入场晚了吗？77.7% 收入在老产品。｜热量 饮食记录 减肥 ｜ AI calorie scanner food tracker diet'),
    ('meta-ads-subscription-app-scaling', '获客与增长', 'Growth & Acquisition', '', '',
     '订阅 App 投 Meta 每天要花多少钱？', 'How Much Does a Subscription App Need for Meta Ads?',
     '订阅 App 投 Meta 广告每天要花多少钱？｜FB 投放 预算 ｜ Meta ads Facebook budget optimization event'),
]
REPORT_ZH = '''---
title: "订阅 App 卖周卡、年卡还是买断？10 国价格与付费墙实测"
slug: app-subscription-pricing
category: "变现与付费墙"
published_at: 2026-12-16
source_basis: "基于 10 国店面与付费墙"
report_no: SR-2026-21
---
# 订阅 App 卖周卡、年卡还是买断？10 国价格与付费墙实测

> 导语：年订阅仍是主力。

## 00 六个可以直接照着算账的事实

- **6.7 周** — 年价中位数只值 6.7 周的周价。

## 01 年订阅是标配

年订阅正文。

#### Exhibit 01 · 周订阅在随机样本里占 42%

图表说明。

## 02 周订阅：拉新最快，挨骂也最狠

提到周卡的扣费评论 73.5% 是 1 星。

### 用户评论里，周卡为什么最招恨

子章节正文。

## 03 买断：只有一成多在卖

土耳其店面的买断价更低。
'''
REPORT_EN = REPORT_ZH.replace('## 02 周订阅：拉新最快，挨骂也最狠', '## 02 Weekly Plans: Fastest Acquisition, Heaviest Backlash')


def index_text(with_description=True):
    header = HEADER if with_description else HEADER[:-1]
    lines = ['\t'.join(header)]
    for n, (slug, cat, cat_en, sub, sub_en, title, title_en, desc) in enumerate(REPORTS, 1):
        row = [str(n), slug, cat, cat_en, sub, sub_en, '2026-12-16', title, title_en, title + ' 洞察。',
               title_en + ' insight.', '来源', 'Source', '/research/%s/' % slug, '/en/research/%s/' % slug,
               '/research/%s/index.md' % slug, '/en/research/%s/index.md' % slug, '/research/covers/%s.jpg' % slug]
        lines.append('\t'.join(row + ([desc] if with_description else [])))
    return '\n'.join(lines) + '\n'


class ResearchCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.cache = self._tmp.name
        self.seed('research-index.tsv', index_text())
        self.seed(os.path.join('research', 'zh', 'app-subscription-pricing.md'), REPORT_ZH)
        self.seed(os.path.join('research', 'en', 'app-subscription-pricing.md'), REPORT_EN)

    def tearDown(self):
        self._tmp.cleanup()

    def seed(self, rel, text, age=0):
        path = os.path.join(self.cache, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        if age:
            os.utime(path, (time.time() - age,) * 2)

    def run_script(self, *argv):
        env = dict(os.environ, STRINGERS_CACHE_DIR=self.cache, STRINGERS_RESEARCH_BASE=UNREACHABLE, PYTHONUTF8='1')
        return subprocess.run([sys.executable, SCRIPT] + list(argv), capture_output=True, text=True,
                              encoding='utf-8', env=env)

    def ranked(self, *argv):
        out = self.run_script('grep', *argv)
        self.assertEqual(out.returncode, 0, out.stderr)
        return re.findall(r'^\d+\. (\S+)', out.stdout, re.M)


class TestResearchScript(ResearchCase):
    def test_compiles_is_executable_and_prints_help(self):
        with open(SCRIPT, encoding='utf-8') as f:
            source = f.read()
        compile(source, SCRIPT, 'exec')
        self.assertTrue(os.access(SCRIPT, os.X_OK))
        self.assertTrue(source.startswith('#!/usr/bin/env python3\n'))
        out = self.run_script('--help')
        self.assertEqual(out.returncode, 0, out.stderr)
        for word in ('grep', 'list', 'read'):
            self.assertIn(word, out.stdout)

    def test_imports_only_the_standard_library(self):
        with open(SCRIPT, encoding='utf-8') as f:
            modules = set(re.findall(r'^(?:import|from) ([a-z_]+)', f.read(), re.M))
        self.assertLessEqual(modules, {'argparse', 'difflib', 'math', 'os', 're', 'shutil', 'ssl', 'subprocess',
                                       'sys', 'tempfile', 'time', 'urllib'})


class TestGrep(ResearchCase):
    def test_chinese_english_and_regex_queries_rank_the_right_report_first(self):
        for query, slug in (('周卡 年卡 买断', 'app-subscription-pricing'),
                            ('周卡|年卡|pricing', 'app-subscription-pricing'),
                            ('weekly annual lifetime', 'app-subscription-pricing'),
                            ('硬付费墙 免费增值', 'hard-paywall-vs-freemium'),
                            ('HARD PAYWALL freemium', 'hard-paywall-vs-freemium'),
                            ('拍照算热量', 'vertical-fitness-diet-calorie'),
                            ('(calorie|diet) scanner', 'vertical-fitness-diet-calorie')):
            with self.subTest(query=query):
                self.assertEqual(self.ranked(query)[0], slug)

    def test_title_and_slug_hits_outrank_description_hits(self):
        # "quiz" is in Quittr's title; "onboarding" only in its description
        self.assertEqual(self.ranked('quiz')[0], 'case-study-quittr-habit-hard-paywall')
        hits = self.ranked('hard paywall')
        self.assertEqual(hits[:2], ['hard-paywall-vs-freemium', 'case-study-quittr-habit-hard-paywall'])

    def test_output_carries_description_and_both_links(self):
        out = self.run_script('grep', '周卡').stdout
        self.assertIn('订阅 App 该卖周卡、年卡还是买断？ | Should Your App Sell Weekly, Annual, or Lifetime Plans?', out)
        self.assertIn('weekly annual lifetime subscription pricing tiers', out)
        self.assertIn('zh: %s/research/app-subscription-pricing/' % UNREACHABLE, out)
        self.assertIn('en: %s/en/research/app-subscription-pricing/' % UNREACHABLE, out)

    def test_plain_words_match_from_their_start_and_plurals_match_singular(self):
        self.assertEqual(self.ranked('ads'), ['meta-ads-subscription-app-scaling'])  # not "downloads"
        self.assertEqual(self.ranked('paywalls')[0], 'hard-paywall-vs-freemium')

    def test_cat_and_limit(self):
        self.assertEqual(self.ranked('app', '--cat', 'verticals'), ['vertical-fitness-diet-calorie'])
        self.assertEqual(self.ranked('App', '--cat', '健康'), ['vertical-fitness-diet-calorie'])
        self.assertEqual(len(self.ranked('app', '--limit', '2')), 2)
        self.assertEqual(self.run_script('grep', 'app', '--cat', 'nope').returncode, 2)

    def test_unbroken_chinese_phrase_falls_back_to_known_pieces(self):
        out = self.run_script('grep', '周卡年卡哪个好')
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('matched its pieces: 周卡 年卡', out.stdout)
        self.assertIn('1. app-subscription-pricing', out.stdout)

    def test_no_match_exits_1_with_a_hint(self):
        out = self.run_script('grep', 'zzzqqq')
        self.assertEqual(out.returncode, 1)
        self.assertIn('No report matches', out.stdout)

    def test_invalid_regex_is_searched_literally(self):
        self.assertEqual(self.run_script('grep', '8×(').returncode, 1)
        self.assertEqual(self.ranked('8× More')[0], 'hard-paywall-vs-freemium')

    def test_index_without_description_column_falls_back_to_the_insight(self):
        self.seed('research-index.tsv', index_text(with_description=False))
        out = self.run_script('grep', '热量')
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('1. vertical-fitness-diet-calorie', out.stdout)
        self.assertIn('洞察。', out.stdout)


class TestList(ResearchCase):
    def test_overview_counts_categories_and_subcategories(self):
        out = self.run_script('list')
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('5 empirical research reports, 4 categories', out.stdout)
        self.assertRegex(out.stdout, r'2\s+变现与付费墙 / Pricing & Paywalls')
        self.assertRegex(out.stdout, r'1\s+健康与生活 / Health & Wellness')

    def test_cat_lists_titles_and_slugs(self):
        out = self.run_script('list', '--cat', 'pricing')
        self.assertIn('2 reports in "pricing"', out.stdout)
        self.assertIn('hard-paywall-vs-freemium\n   硬付费墙真能多赚 8 倍吗？ | Do Hard Paywalls', out.stdout)


class TestRead(ResearchCase):
    def test_default_is_key_findings_plus_outline_plus_page_link(self):
        out = self.run_script('read', 'app-subscription-pricing')
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertTrue(out.stdout.startswith('SR-2026-21 | 变现与付费墙 | 2026-12-16 | 基于 10 国店面与付费墙\n'))
        self.assertIn('## 00 六个可以直接照着算账的事实', out.stdout)
        self.assertIn('6.7 周', out.stdout)
        self.assertNotIn('年订阅正文', out.stdout)                       # later sections: outline only
        self.assertIn('02 周订阅：拉新最快，挨骂也最狠\n  用户评论里，周卡为什么最招恨', out.stdout)
        self.assertNotIn('Exhibit 01', out.stdout)                      # exhibit captions stay out of the outline
        self.assertNotIn('title:', out.stdout)                          # frontmatter stripped
        self.assertIn('link this in your answer): %s/research/app-subscription-pricing/\n' % UNREACHABLE, out.stdout)

    def test_section_prefers_chapter_headings_and_includes_subsections(self):
        out = self.run_script('read', 'app-subscription-pricing', '--section', '周订阅')
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('## 02 周订阅：拉新最快，挨骂也最狠', out.stdout)
        self.assertIn('73.5% 是 1 星', out.stdout)
        self.assertIn('子章节正文', out.stdout)
        self.assertNotIn('图表说明', out.stdout)                         # the Exhibit caption that also says 周订阅
        self.assertNotIn('## 03', out.stdout)

    def test_section_falls_back_to_body_text_then_to_the_outline(self):
        out = self.run_script('read', 'app-subscription-pricing', '--section', '土耳其')
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('showing the section that mentions it most', out.stdout)
        self.assertIn('## 03 买断', out.stdout)
        out = self.run_script('read', 'app-subscription-pricing', '--section', 'zzzqqq')
        self.assertEqual(out.returncode, 1)
        self.assertIn('No section mentions "zzzqqq"', out.stdout)
        self.assertIn('01 年订阅是标配', out.stdout)

    def test_lang_en_reads_the_english_report_and_links_the_en_page(self):
        out = self.run_script('read', 'app-subscription-pricing', '--lang', 'en', '--section', 'weekly')
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('## 02 Weekly Plans', out.stdout)
        self.assertIn('link this in your answer): %s/en/research/app-subscription-pricing/\n' % UNREACHABLE, out.stdout)

    def test_full_outline_and_pasted_url(self):
        full = self.run_script('read', 'app-subscription-pricing', '--full').stdout
        for needle in ('年订阅正文', '图表说明', '土耳其'):
            self.assertIn(needle, full)
        outline = self.run_script('read', 'https://stringers.io/research/app-subscription-pricing/', '--outline')
        self.assertEqual(outline.returncode, 0, outline.stderr)
        self.assertIn('00 六个可以直接照着算账的事实', outline.stdout)
        self.assertNotIn('6.7 周', outline.stdout)

    def test_unknown_slug_suggests_the_closest_one(self):
        out = self.run_script('read', 'hard-paywal-freemium')
        self.assertEqual(out.returncode, 2)
        self.assertIn('Did you mean: hard-paywall-vs-freemium', out.stderr)
        self.assertEqual(out.stdout, '')


class TestCache(ResearchCase):
    def test_fresh_cache_needs_no_network(self):
        out = self.run_script('grep', '周卡')
        self.assertEqual(out.returncode, 0)
        self.assertEqual(out.stderr, '')

    def test_stale_cache_is_used_when_offline(self):
        self.seed('research-index.tsv', index_text(), age=7 * 3600)       # past the 6 h TTL
        out = self.run_script('grep', '周卡')
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('offline', out.stderr)
        self.assertIn('1. app-subscription-pricing', out.stdout)

    def test_refresh_falls_back_to_the_cache_when_offline(self):
        out = self.run_script('grep', '周卡', '--refresh')
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('offline', out.stderr)

    def test_no_cache_and_no_network_is_a_clear_error(self):
        os.remove(os.path.join(self.cache, 'research-index.tsv'))
        out = self.run_script('grep', '周卡')
        self.assertEqual(out.returncode, 2)
        self.assertIn('no cached copy', out.stderr)
        self.assertNotIn('Traceback', out.stderr)


class TestResearchTrackDoc(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(SKILL, 'references', 'research.md'), encoding='utf-8') as f:
            self.text = f.read()

    def test_documents_the_two_step_flow_with_the_bundled_script(self):
        for needle in ('python3 <skill-dir>/scripts/research.py grep ',
                       'python3 <skill-dir>/scripts/research.py read ',
                       '--section', '--lang en',
                       'https://stringers.io/research/<slug>/',
                       'https://stringers.io/en/research/<slug>/',
                       'https://stringers.io/research/index.tsv',
                       '84 bilingual', 'zero login, no API key'):
            self.assertIn(needle, self.text, needle)

    def test_draws_the_line_against_the_live_market_track(self):
        self.assertIn('[market.md](market.md)', self.text)
        self.assertIn('This track first', self.text)
        self.assertIn('One specific app or competitor right now', self.text)

    def test_category_counts_add_up_to_84(self):
        counts = [int(n) for n in re.findall(r'^\| [^|]+ \| (\d+) \|', self.text, re.M)]
        self.assertEqual(len(counts), 8)
        self.assertEqual(sum(counts), 84)


if __name__ == '__main__':
    unittest.main()
