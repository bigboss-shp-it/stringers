"""Regression tests for the on-demand tool commands (skills/stringers/tools/). Standard library only.

A tool command (`/preflight`, `/paywall`, ...) is one markdown file that is read only when the user calls it.
These tests keep the suite cheap and honest: the always-on skill description does not grow, SKILL.md routes
every tool with a few lines, each tool file stays small and points at the track it reuses instead of copying
it, no link is dead, and the bundled scanner really runs offline and read-only the way `/preflight` calls it.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'stringers')
TOOLS = os.path.join(SKILL, 'tools')
SCANNER = os.path.join(SKILL, 'scripts', 'stringer-preflight')

MIN_LINES, MAX_LINES = 60, 110       # one tool file: enough for a contract, too short to restate a track
MAX_TOOL_BYTES = 8000
MAX_ROUTING_LINES = 16               # the whole Tool Commands block in SKILL.md, heading and table included
MAX_ROUTING_BYTES_PER_TOOL = 300     # one table row
LINK_RE = re.compile(r'\]\(([^)#\s]+)(?:#[^)]*)?\)')


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def tool_names():
    return sorted(n[:-3] for n in os.listdir(TOOLS) if n.endswith('.md') and n != 'README.md')


def routing_block():
    m = re.search(r'^## Tool Commands[^\n]*\n(.*?)(?=^## )', read(os.path.join(SKILL, 'SKILL.md')), re.M | re.S)
    return m.group(0) if m else ''


def relative_links(path):
    return [t for t in LINK_RE.findall(read(path)) if not re.match(r'[a-z]+:', t)]


class TestToolRouting(unittest.TestCase):
    def setUp(self):
        self.skill = read(os.path.join(SKILL, 'SKILL.md'))
        self.block = routing_block()

    def test_skill_has_a_tool_commands_section_before_the_restraint_rules(self):
        self.assertTrue(self.block, 'SKILL.md has no "## Tool Commands" section')
        self.assertLess(self.skill.index('## Routing'), self.skill.index('## Tool Commands'))
        self.assertLess(self.skill.index('## Tool Commands'), self.skill.index('## Non-negotiable restraint'))

    def test_first_tools_exist(self):
        for name in ('preflight', 'paywall', 'pricing'):
            self.assertIn(name, tool_names())

    def test_every_tool_file_is_routed_and_every_route_resolves(self):
        routed = set(re.findall(r'\]\(tools/([a-z0-9-]+)\.md\)', self.block)) - {'README'}
        self.assertEqual(set(tool_names()), routed)
        for name in tool_names():
            row = next((line for line in self.block.splitlines() if '(tools/%s.md)' % name in line), '')
            self.assertIn('`/%s`' % name, row, 'the routing row for %s does not name its slash command' % name)
            self.assertTrue(row.startswith('|'), 'route %s with a table row' % name)

    def test_routing_covers_slash_commands_and_website_short_instructions(self):
        heading = self.block.splitlines()[0]
        for trigger in ('`/preflight`', '`/paywall`', '`/pricing`'):
            self.assertIn(trigger, heading)
        for trigger in ('用 Stringers 的 /preflight', 'Use Stringers /paywall', '/stringers preflight', '/stringers pricing'):
            self.assertIn(trigger, self.block)
        self.assertIn('(tools/README.md)', self.block)
        self.assertRegex(self.block, r'read that one file')      # load one tool on demand, not the whole folder

    def test_routing_block_stays_a_few_lines(self):
        lines = [line for line in self.block.splitlines() if line.strip()]
        self.assertLessEqual(len(lines), MAX_ROUTING_LINES)
        rows = [line for line in lines if re.match(r'\| `/', line)]
        self.assertEqual(len(rows), len(tool_names()))
        for row in rows:
            self.assertLessEqual(len(row.encode('utf-8')), MAX_ROUTING_BYTES_PER_TOOL, row[:60])

    def test_readme_index_lists_every_tool(self):
        index = read(os.path.join(TOOLS, 'README.md'))
        self.assertEqual(set(tool_names()), set(re.findall(r'\]\(([a-z0-9-]+)\.md\)', index)))
        for name in tool_names():
            self.assertIn('`/%s`' % name, index)
        self.assertLessEqual(len(index.splitlines()), 40)


class TestNoAlwaysOnBloat(unittest.TestCase):
    def test_there_is_still_exactly_one_skill(self):
        # Every SKILL.md puts its description into the system prompt of every session. Tools must not add one.
        found = [os.path.relpath(os.path.join(d, n), ROOT) for d, _, names in os.walk(os.path.join(ROOT, 'skills'))
                 for n in names if n.lower() == 'skill.md']
        self.assertEqual(found, [os.path.join('skills', 'stringers', 'SKILL.md')])

    def test_tool_files_have_no_frontmatter(self):
        for name in tool_names() + ['README']:
            self.assertFalse(read(os.path.join(TOOLS, name + '.md')).startswith('---'), name)

    def test_description_does_not_carry_the_tool_commands(self):
        desc = re.search(r'^description: "(.*)"$', read(os.path.join(SKILL, 'SKILL.md')), re.M).group(1)
        for name in tool_names():
            self.assertNotIn('/' + name, desc)

    def test_tool_files_are_between_60_and_110_lines_and_small(self):
        for name in tool_names():
            path = os.path.join(TOOLS, name + '.md')
            text = read(path)
            with self.subTest(tool=name):
                self.assertGreaterEqual(len(text.splitlines()), MIN_LINES)
                self.assertLessEqual(len(text.splitlines()), MAX_LINES)
                self.assertLessEqual(os.path.getsize(path), MAX_TOOL_BYTES)
                self.assertTrue(text.startswith('# `/%s`' % name))

    def test_tool_files_do_not_copy_their_reference(self):
        # A tool adds the command's contract; the track's own rules stay in references/. Any long line that
        # appears verbatim in both is a copy that will drift.
        references = os.path.join(SKILL, 'references')
        long_lines = {}
        for n in os.listdir(references):
            for line in read(os.path.join(references, n)).splitlines():
                line = line.strip()
                if len(line) >= 80 and not line.startswith(('curl ', 'python3 ', '|')):
                    long_lines[line] = n
        for name in tool_names():
            for line in read(os.path.join(TOOLS, name + '.md')).splitlines():
                self.assertNotIn(line.strip(), long_lines, '%s.md copies a line from references/' % name)


class TestToolLinks(unittest.TestCase):
    def test_no_dead_relative_links(self):
        files = [os.path.join(TOOLS, n) for n in os.listdir(TOOLS) if n.endswith('.md')]
        for path in files:
            for target in relative_links(path):
                resolved = os.path.normpath(os.path.join(os.path.dirname(path), target))
                self.assertTrue(os.path.exists(resolved), '%s -> %s' % (os.path.relpath(path, ROOT), target))
        for target in re.findall(r'\]\((tools/[^)#\s]+)\)', routing_block()):
            self.assertTrue(os.path.isfile(os.path.join(SKILL, target)), target)

    def test_every_tool_reuses_an_existing_track(self):
        for name in tool_names():
            refs = [t for t in relative_links(os.path.join(TOOLS, name + '.md')) if t.startswith('../references/')]
            self.assertTrue(refs, '%s.md does not point at a references/ track' % name)

    def test_skill_dir_paths_named_in_tools_exist(self):
        for name in tool_names():
            for rel in re.findall(r'<skill-dir>/([\w./-]+)', read(os.path.join(TOOLS, name + '.md'))):
                self.assertTrue(os.path.exists(os.path.join(SKILL, rel)), '%s.md names <skill-dir>/%s' % (name, rel))


class TestPreflightToolContract(unittest.TestCase):
    def setUp(self):
        self.text = read(os.path.join(TOOLS, 'preflight.md'))

    def test_reuses_the_track_and_the_bundled_scanner(self):
        self.assertIn('(../references/preflight.md)', self.text)
        self.assertIn('python3 <skill-dir>/scripts/stringer-preflight .', self.text)
        self.assertIn('--metadata', self.text)
        self.assertIn('fastlane/metadata', self.text)
        self.assertIn('never download it', self.text)

    def test_report_contract(self):
        self.assertIn('Verdict: BLOCKED', self.text)
        self.assertRegex(self.text, r'Scanned \d+ files in \d+ms')
        positions = [self.text.index(s) for s in ('CRITICAL (', 'HIGH (', 'WARN (')]
        self.assertEqual(positions, sorted(positions))
        for anchor in ('Rule ids', 'guideline numbers', 'Minimal fix', '**Complete.**', '**Nothing added.**',
                       'preflight-ignore', '5 manual checks', 'all five', 'Reply in the language'):
            self.assertIn(anchor, self.text)

    def test_manual_checks_are_carried_over_from_the_scanner_not_restated(self):
        scanner = read(SCANNER)
        checks = re.search(r'MANUAL_CHECKS = \[(.*?)\]', scanner, re.S).group(1)
        for check in re.findall(r"'((?:[^'\\]|\\.)+)'", checks):
            self.assertNotIn(check[:40], self.text)

    def test_stops_and_waits_before_any_edit(self):
        stop = self.text[self.text.index('## 3. Stop and ask'):self.text.index('## After the user answers')]
        self.assertIn('which findings to fix', stop)
        self.assertIn('Then wait', stop)
        self.assertRegex(stop, r'Do not edit, create, or delete any file')
        after = self.text[self.text.index('## After the user answers'):]
        self.assertIn('Step 2', after)
        self.assertIn('only the approved findings', after)

    def test_never_rewrites_ui_or_payment_architecture(self):
        self.assertRegex(self.text, r'redesign, a new navigation structure, or a payment-provider migration plan is not')


class TestPaywallToolContract(unittest.TestCase):
    def setUp(self):
        self.text = read(os.path.join(TOOLS, 'paywall.md'))

    def test_reuses_the_flows_track_and_the_zero_login_library(self):
        self.assertIn('(../references/flows.md)', self.text)
        for url in ('curl -s https://stringers.io/flows/index.tsv', 'curl -s https://stringers.io/flows/cards/<slug>.md',
                    'https://stringers.io/flows/img/<slug>/<NN>.jpg'):
            self.assertIn(url, self.text)

    def test_steps_come_in_contract_order(self):
        order = ['## 1. Read the project first', '## 2. Pull three real benchmarks', '## 3. Report',
                 '## 4. Ask before touching code']
        positions = [self.text.index(h) for h in order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('No onboarding or paywall code yet?', self.text)

    def test_benchmark_discipline_two_clean_one_warning(self):
        self.assertIn('**Two positive benchmarks**', self.text)
        self.assertIn('`backlash_pct <= 25`', self.text)
        self.assertIn('**One negative lesson**', self.text)
        self.assertIn('`backlash_pct >= 45`', self.text)
        self.assertIn('empty `backlash_pct` cannot fill either slot', self.text)
        self.assertRegex(self.text, r'not the app\'s overall bad-review rate or a refund rate')
        self.assertIn('Use only screenshot URLs that appear in a card', self.text)

    def test_report_is_tied_to_the_project_and_covers_the_five_rebuild_parts(self):
        self.assertIn('**3–5 flaws in this project**', self.text)
        self.assertIn('`file:line`', self.text)
        for part in ('**Onboarding steps**', '**Value anchor**', '**Price ladder**', '**Trial terms**',
                     '**Retention / exit**', '**Reference screens**', 'Reply in the language'):
            self.assertIn(part, self.text)

    def test_asks_before_touching_code_even_on_a_rebuild_request(self):
        ask = self.text[self.text.index('## 4. Ask before touching code'):]
        self.assertIn('Then wait', ask)
        self.assertIn('overrides the proceed-directly case in `flows.md` Step 4', ask)
        self.assertIn('(preflight.md)', ask)


class TestPricingToolContract(unittest.TestCase):
    def setUp(self):
        self.text = read(os.path.join(TOOLS, 'pricing.md'))

    def test_reuses_the_paywall_library_and_the_playbook_reader(self):
        for link in ('(../references/flows.md)', '(../references/research.md)'):
            self.assertIn(link, self.text)
        for call in ('curl -s https://stringers.io/flows/index.tsv', 'curl -s https://stringers.io/flows/cards/<slug>.md',
                     'python3 <skill-dir>/scripts/research.py read subscription-app-pricing-tiers',
                     'python3 <skill-dir>/scripts/research.py read hard-vs-soft-paywall-placement',
                     'python3 <skill-dir>/scripts/research.py read subscription-app-real-net-margin'):
            self.assertIn(call, self.text)
        self.assertIn('Skip the live API', self.text)      # the zero-login sources are enough; trial quota stays the user's

    def test_steps_come_in_contract_order(self):
        order = ['## 1. What they sell today', '## 2. Pull the evidence', '## 3. Report', '## 4. Stop and ask',
                 '## After the user answers']
        positions = [self.text.index(h) for h in order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('No project:', self.text)             # an idea with no code is a first-class case

    def test_peers_need_real_pricing_and_anchors_are_looked_at(self):
        self.assertIn('non-empty `pricing`', self.text)
        self.assertIn('Aim for 5–8', self.text)
        self.assertIn('`backlash_pct >= 45`', self.text)
        self.assertIn('visible only on the screen', self.text)

    def test_never_invents_conversion_ltv_or_a_forecast(self):
        honest = self.text[self.text.index('Keeping the numbers honest'):self.text.index('## 3. Report')]
        self.assertRegex(honest, r'no conversion rate, retention curve or LTV per plan')
        self.assertIn('Do not produce one', honest)
        self.assertIn('revenue projection', honest)
        self.assertIn('exactly as printed', honest)
        self.assertIn('not a refund rate', honest)
        self.assertRegex(honest, r'not as a forecast for this app')
        self.assertIn('shown with its arithmetic', honest)

    def test_report_gives_a_verdict_per_plan_and_says_what_it_cannot_tell(self):
        for part in ('**Verdict**', '**What comparable apps charge**', '**Recommended ladder**',
                     '**Weekly, annual, lifetime: one verdict each**', '**Hard wall or freemium**',
                     '**What a download is worth**', '**What this does not tell you**', '**Today vs. recommended**',
                     '`file:line`', 'Reply in the language'):
            self.assertIn(part, self.text)

    def test_stops_before_any_change_and_keeps_round_two_to_pricing(self):
        stop = self.text[self.text.index('## 4. Stop and ask'):self.text.index('## After the user answers')]
        self.assertIn('Then wait', stop)
        self.assertRegex(stop, r'no file is edited, created or deleted in this turn')
        after = self.text[self.text.index('## After the user answers'):]
        for anchor in ('**They want something different**', 'it is their product', '**A partial yes**',
                       '**With a project**', '**Without a project**', 'write no file unless asked',
                       'never typed into the UI', 'App Store Connect product table'):
            self.assertIn(anchor, after)
        # /pricing does not redesign the paywall or change the wall: that job belongs to /paywall
        self.assertRegex(after, r'Leave layout, copy, onboarding and the wall type alone')
        self.assertIn('(paywall.md)', after)


FIXTURE = {
    'package.json': json.dumps({'name': 'demo', 'dependencies': {
        'expo': '~52.0.0', 'react': '18.3.1', 'react-native': '0.76.0', 'expo-camera': '~16.0.0',
        '@stripe/stripe-react-native': '0.38.6', '@react-native-async-storage/async-storage': '1.23.1'}}, indent=2),
    'app.json': json.dumps({'expo': {'name': 'Demo', 'slug': 'demo', 'plugins': [],
                                     'ios': {'bundleIdentifier': 'app.demo', 'infoPlist': {}}}}, indent=2),
    'App.tsx': "import { StripeProvider } from '@stripe/stripe-react-native';\n"
               "export default function App() {\n  return <StripeProvider publishableKey=\"\" />;\n}\n",
    'src/config.ts': "export const API_BASE_URL = 'http://localhost:8787';\n",
    'src/auth.ts': "import { supabase } from './supabase';\n"
                   "export const register = (email: string, password: string) =>\n"
                   "  supabase.auth.signUp({ email, password });\n",
    'src/camera.tsx': "import { CameraView } from 'expo-camera';\nexport default CameraView;\n",
    'src/ai.ts': "export const ask = (body: string) =>\n"
                 "  fetch('https://api.openai.com/v1/chat/completions', { method: 'POST', body });\n",
    'store/metadata/en-US/name.txt': 'Demo\n',
    'store/metadata/en-US/description.txt': 'A demo app.\n\nNow also available on Android.\n',
    'store/metadata/en-US/privacy_url.txt': 'https://demo.app/privacy\n',
    'store/metadata/en-US/support_url.txt': 'https://demo.app/support\n',
}

# Runs the bundled scanner with every socket call turned into an error: a scan that passes is provably offline.
OFFLINE_RUNNER = (
    "import runpy, socket, sys\n"
    "def blocked(*a, **k):\n"
    "    raise RuntimeError('stringer-preflight tried to open a network connection')\n"
    "socket.socket = socket.create_connection = socket.getaddrinfo = blocked\n"
    "sys.argv = sys.argv[1:]\n"
    "runpy.run_path(sys.argv[0], run_name='__main__')\n")


class TestPreflightCommandRunsOffline(unittest.TestCase):
    """The exact call tools/preflight.md documents, on this branch's bundled scanner."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='tools-suite-')
        self.addCleanup(shutil.rmtree, self.root, True)
        for rel, content in FIXTURE.items():
            path = os.path.join(self.root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)

    def snapshot(self):
        out = {}
        for d, _, names in os.walk(self.root):
            for n in names:
                p = os.path.join(d, n)
                with open(p, 'rb') as f:
                    out[os.path.relpath(p, self.root)] = hashlib.sha256(f.read()).hexdigest()
        return out

    def run_scanner(self, *args):
        return subprocess.run([sys.executable, '-c', OFFLINE_RUNNER, SCANNER, '.'] + list(args),
                              capture_output=True, text=True, cwd=self.root)

    def test_documented_command_reports_all_three_severities_offline_and_read_only(self):
        before = self.snapshot()
        out = self.run_scanner()
        self.assertEqual(out.returncode, 2, out.stderr)           # 2 = BLOCKED, a result and not a failure
        self.assertRegex(out.stdout, r'(?m)^Scanned \d+ files in \d+ms$')
        verdict = re.search(r'(?m)^Verdict: BLOCKED - (\d+) critical, (\d+) high, (\d+) warn$', out.stdout)
        self.assertTrue(verdict, out.stdout)
        critical, high, warn = map(int, verdict.groups())
        self.assertGreaterEqual(critical, 3)
        self.assertGreaterEqual(high, 2)
        self.assertGreaterEqual(warn, 1)
        for rule, where in (('IOS-AUTH-002', 'src/auth.ts:3'), ('IOS-BUILD-001', 'src/config.ts:1'),
                            ('IOS-PLIST-001', 'src/camera.tsx:1'), ('IOS-IAP-003', 'App.tsx:1'),
                            ('IOS-AI-001', 'src/ai.ts:2'), ('IOS-META-002', 'src/auth.ts:3')):
            self.assertRegex(out.stdout, r'%s  \[[^\]]+\]\n  [^\n]+\n  at   %s\n' % (rule, re.escape(where)))
        self.assertEqual(len(re.findall(r'(?m)^  \d\. ', out.stdout.split('Manual checks')[1])), 5)
        self.assertEqual(before, self.snapshot())                 # nothing written, nothing changed

    def test_metadata_outside_fastlane_is_only_audited_with_the_flag(self):
        plain = self.run_scanner()
        self.assertNotIn('IOS-META-001', plain.stdout)
        with_flag = self.run_scanner('--metadata', 'store/metadata')
        self.assertEqual(with_flag.returncode, 2, with_flag.stderr)
        self.assertRegex(with_flag.stdout, r'IOS-META-001  \[Apple 2\.3\]\n[^\n]+\n  at   store/metadata/en-US/description\.txt:3')

    def test_json_report_matches_the_text_verdict(self):
        report = json.loads(self.run_scanner('--json').stdout)
        self.assertEqual(report['verdict'], 'BLOCKED')
        self.assertEqual(sorted(set(f['severity'] for f in report['findings'])), ['CRITICAL', 'HIGH', 'WARN'])
        for f in report['findings']:
            for key in ('rule_id', 'guideline', 'file', 'fix'):
                self.assertTrue(f[key], f)


if __name__ == '__main__':
    unittest.main()
