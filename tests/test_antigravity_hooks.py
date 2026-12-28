"""Native Google Antigravity hooks.json, protojson contracts, allowlists, diff guard and skills."""
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import unittest
from unittest.mock import patch

import test_runtime as runtime
import test_setup as setup

ROOT, SCRIPTS = runtime.ROOT, runtime.SCRIPTS
sys.path.insert(0, str(SCRIPTS))
from axiarch_hook import antigravity_command, codex_command, read_allowlist


class AntigravityHookTests(unittest.TestCase):
    setUp = runtime.RuntimeTests.setUp
    run_cmd = runtime.RuntimeTests.run_cmd
    tree_bytes = runtime.RuntimeTests.tree_bytes
    install_source = setup.SetupTests.install_source
    git = runtime.RuntimeTests.git

    def fixture(self, language='Japanese'):
        shutil.copytree(SCRIPTS, self.target / 'axiarch-scripts')
        (self.target / 'AXIARCH.md').write_text(f'Project Native Language: {language}\n', encoding='utf-8')
        (self.target / 'nested').mkdir()
        dest = self.target / '.agents/hooks.json'
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / '.agents/hooks.json', dest)
        pointer = self.target / '.agents/rules/prompt_pointer.md'
        pointer.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / '.agents/rules/prompt_pointer.md', pointer)
        self.cache = self.root / 'agy-cache'
        self.cache.mkdir(exist_ok=True)

    def run_agy_hook(self, event, payload, extra=None, expected=0):
        """Simulate Antigravity hooks.json execution (CWD = .agents/, camelCase protojson)."""
        config = json.loads((self.target / '.agents/hooks.json').read_text(encoding='utf-8'))
        env = dict(self.env, TMPDIR=str(self.cache), AXIARCH_REMINDER_TTL_SECONDS='0')
        env.update(extra or {})
        outputs = []
        hook_cwd = self.target / '.agents'
        for _, spec in config.items():
            if not spec.get('enabled', True):
                continue
            entries = spec.get(event, [])
            if event in ('PreToolUse', 'PostToolUse'):
                tool_name = payload.get('toolCall', {}).get('name', '')
                for group in entries:
                    matcher = group.get('matcher', '')
                    if matcher and matcher != '*' and not re.search(matcher, tool_name):
                        continue
                    for handler in group.get('hooks', []):
                        outputs.append(self.run_cmd(
                            ['bash', '-c', handler['command']],
                            text=json.dumps(payload), env=env, cwd=hook_cwd, expected=expected
                        ))
            else:
                for handler in entries:
                    outputs.append(self.run_cmd(
                        ['bash', '-c', handler['command']],
                        text=json.dumps(payload), env=env, cwd=hook_cwd, expected=expected
                    ))
        self.assertEqual(len(outputs), 1, f'expected one handler for {event}')
        return outputs[0]

    def test_config_matches_fixed_antigravity_launchers(self):
        config = json.loads((ROOT / '.agents/hooks.json').read_text(encoding='utf-8'))
        self.assertIn('axiarch', config)
        spec = config['axiarch']
        self.assertIs(spec['enabled'], True)
        self.assertEqual(spec['SessionStart'][0]['command'], antigravity_command('axiarch-init-task-md.sh'))
        self.assertEqual(spec['PreInvocation'][0]['command'], antigravity_command('axiarch-boot-reminder.sh'))
        self.assertEqual(spec['PreToolUse'][0]['hooks'][0]['command'], antigravity_command('axiarch-protect-antifull.sh'))
        self.assertEqual(spec['PostToolUse'][0]['hooks'][0]['command'], antigravity_command('axiarch-diff-guard.sh', event='PostToolUse'))
        self.assertEqual(spec['PostInvocation'][0]['command'], antigravity_command('axiarch-diff-guard.sh', event='PostInvocation'))

    def test_session_start_and_pre_invocation_protojson_lifecycle(self):
        for lang, heading in (('Japanese', 'タスク'), ('English', 'Task')):
            with self.subTest(language=lang):
                self.target = self.root / ('agy-life-' + lang)
                self.target.mkdir()
                self.fixture(language=lang)
                cid = 'ec33ebf9-0cba-4100-8142-c61503f6c587'
                # SessionStart with workspacePaths (cwd omitted, per Antigravity SessionStart docs)
                res = self.run_agy_hook('SessionStart', {
                    'conversationId': cid,
                    'workspacePaths': [str(self.target)],
                    'hookEventName': 'SessionStart',
                })
                out = json.loads(res.stdout)
                self.assertEqual(list(out.keys()), ['injectSteps'])
                msg = out['injectSteps'][0]['systemMessage']['systemMessage']
                self.assertIn('[AXIARCH TASK STATE]', msg)
                self.assertIn('update_steps', msg)
                self.assertNotIn('[TASK STATE WARNING]', msg)
                docs = self.target / '.axiarch/sessions' / cid
                self.assertIn(heading, (docs / 'task.md').read_text(encoding='utf-8'))

                # Resume preserves existing session content
                (docs / 'task.md').write_text('保持する記録 / Keep this session\n', encoding='utf-8')
                before = self.tree_bytes()
                self.run_agy_hook('SessionStart', {
                    'conversationId': cid,
                    'cwd': str(self.target / 'nested'),
                    'hookEventName': 'SessionStart',
                })
                self.assertEqual(self.tree_bytes(), before)

                # PreInvocation invocationNum == 0 emits full reminder + Check D via lastUserInput
                res0 = self.run_agy_hook('PreInvocation', {
                    'conversationId': cid,
                    'cwd': str(self.target / 'nested'),
                    'invocationNum': 0,
                    'initialNumSteps': 1,
                    'lastUserInput': 'セキュリティ設計を見直して',
                    'hookEventName': 'PreInvocation',
                })
                out0 = json.loads(res0.stdout)
                self.assertEqual(list(out0.keys()), ['injectSteps'])
                msg0 = out0['injectSteps'][0]['systemMessage']['systemMessage']
                self.assertIn('[AXIARCH BOOT]', msg0)
                self.assertIn('[LOAD REVIEW]', msg0)
                self.assertIn('security', msg0)
                self.assertIn(str(docs), msg0)

                # PreInvocation invocationNum > 0 short-circuits to empty JSON
                for inv in (1, 2, 10):
                    res_n = self.run_agy_hook('PreInvocation', {
                        'conversationId': cid,
                        'cwd': str(self.target),
                        'invocationNum': inv,
                        'lastUserInput': 'セキュリティ設計を見直して',
                        'hookEventName': 'PreInvocation',
                    })
                    self.assertEqual(json.loads(res_n.stdout), {})

                # TTL short-circuit applies when invocationNum == 0 and no review hints
                (docs / 'task.md').write_text('| AXIARCH.md | security |\n', encoding='utf-8')
                ttl_extra = {'AXIARCH_REMINDER_TTL_SECONDS': '1800'}
                r1 = self.run_agy_hook('PreInvocation', {
                    'conversationId': cid,
                    'cwd': str(self.target),
                    'invocationNum': 0,
                    'lastUserInput': 'continue work',
                    'hookEventName': 'PreInvocation',
                }, extra=ttl_extra)
                self.assertIn('[AXIARCH BOOT]', json.loads(r1.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
                r2 = self.run_agy_hook('PreInvocation', {
                    'conversationId': cid,
                    'cwd': str(self.target),
                    'invocationNum': 0,
                    'lastUserInput': 'continue work',
                    'hookEventName': 'PreInvocation',
                }, extra=ttl_extra)
                self.assertIn('[AXIARCH REMINDER]', json.loads(r2.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

    def test_pre_tool_use_blocks_existing_writes_with_exit_0_deny_and_allows_safe_paths(self):
        self.fixture()
        existing = self.target / 'nested/既存 file.txt'
        existing.write_text('keep original\n', encoding='utf-8')
        artifact_dir = self.root / 'artifacts'
        artifact_dir.mkdir()
        artifact_file = artifact_dir / 'plan.md'
        artifact_file.write_text('draft\n', encoding='utf-8')
        escaped_link = artifact_dir / 'escape.txt'
        escaped_link.symlink_to(existing)

        def call(name, args, extra_fields=None):
            payload = {
                'conversationId': 'conv-1',
                'cwd': str(self.target / 'nested'),
                'artifactDirectoryPath': str(artifact_dir),
                'hookEventName': 'PreToolUse',
                'toolCall': {'id': 'call_1', 'name': name, 'args': args},
            }
            if extra_fields:
                payload.update(extra_fields)
            res = self.run_agy_hook('PreToolUse', payload, expected=0)
            return json.loads(res.stdout), res.stderr

        # Existing file via write_file (Path / path) and write_to_file (TargetFile) -> exit 0 + decision: deny
        ws_symlink = self.target / 'nested/link-out.txt'
        ws_symlink.symlink_to(existing)
        for tool, args in (
            ('write_file', {'Path': str(existing), 'Content': 'x', 'Overwrite': True}),
            ('write_file', {'path': '既存 file.txt', 'Content': 'x'}),
            ('write_to_file', {'TargetFile': str(existing), 'CodeContent': 'x', 'Overwrite': True}),
            ('write_file', {'Path': str(existing), 'Content': 'x', 'Append': True, 'Overwrite': True}),
            # Append: true must still validate flags, path presence, and reject symlinks
            ('write_file', {'Path': str(existing), 'Content': 'x', 'Append': True, 'Overwrite': 'true'}),
            ('write_file', {'Path': str(existing), 'Content': 'x', 'Append': True, 'append': False}),
            ('write_file', {'Content': 'x', 'Append': True}),
            ('write_file', {'Path': str(ws_symlink), 'Content': 'x', 'Append': True}),
            # Symlink inside artifactDirectoryPath pointing to workspace file must still be denied
            ('write_file', {'Path': str(escaped_link), 'Content': 'x', 'Overwrite': True}),
            # Ambiguous / missing path -> fail-closed deny with exit 0
            ('write_file', {'Path': 'a.txt', 'path': 'b.txt', 'Content': 'x'}),
            ('write_file', {'Content': 'x'}),
        ):
            with self.subTest(tool=tool, args=args):
                out, _ = call(tool, args)
                self.assertEqual(out['decision'], 'deny')
                self.assertTrue(out.get('reason'))

        # New file, Append: true (without Overwrite), and real artifact file -> allow
        for tool, args in (
            ('write_file', {'Path': str(self.target / 'nested/new.txt'), 'Content': 'x'}),
            ('write_to_file', {'TargetFile': str(self.target / 'nested/new2.txt'), 'CodeContent': 'x'}),
            ('write_file', {'Path': str(existing), 'Content': 'more', 'Append': True}),
            ('write_file', {'Path': str(artifact_file), 'Content': 'updated', 'Overwrite': True}),
        ):
            with self.subTest(allowed_tool=tool, args=args):
                out, _ = call(tool, args)
                self.assertEqual(out, {'decision': 'allow'})

    def test_antigravity_allowlist_isolation_and_fail_closed_security(self):
        self.fixture()
        existing = self.target / 'existing.txt'
        existing.write_text('keep\n', encoding='utf-8')
        # Claude/Codex allowlists must never grant Antigravity permission
        for other in ('.claude', '.codex'):
            folder = self.target / other
            folder.mkdir(exist_ok=True)
            (folder / 'axiarch-overwrite-allow.txt').write_text('existing.txt\n', encoding='utf-8')

        def call_write():
            res = self.run_agy_hook('PreToolUse', {
                'conversationId': 'conv-allow',
                'cwd': str(self.target),
                'hookEventName': 'PreToolUse',
                'toolCall': {'id': 'c1', 'name': 'write_file', 'args': {'Path': 'existing.txt', 'Overwrite': True}},
            }, expected=0)
            return json.loads(res.stdout)

        self.assertEqual(call_write()['decision'], 'deny')

        # Valid .agents/axiarch-overwrite-allow.txt grants permission
        allow = self.target / '.agents/axiarch-overwrite-allow.txt'
        allow.write_text('# comment\nexisting.txt\n', encoding='utf-8')
        self.assertEqual(call_write(), {'decision': 'allow'})

        # Damaged/unsafe .agents/axiarch-overwrite-allow.txt fails closed (exit 0 + deny)
        outside = self.root / 'outside-allow.txt'
        outside.write_text('existing.txt\n', encoding='utf-8')
        for kind in ('symlink', 'hardlink', 'fifo', 'directory', 'invalid-utf8', 'nul'):
            with self.subTest(kind=kind):
                if allow.is_dir():
                    allow.rmdir()
                elif allow.exists() or allow.is_symlink():
                    allow.unlink()
                if kind == 'symlink':
                    allow.symlink_to(outside)
                elif kind == 'hardlink':
                    os.link(outside, allow)
                elif kind == 'fifo':
                    os.mkfifo(allow)
                elif kind == 'directory':
                    allow.mkdir()
                elif kind == 'invalid-utf8':
                    allow.write_bytes(b'existing.txt\n\xff\n')
                else:
                    allow.write_bytes(b'existing.txt\n\x00\n')
                self.assertEqual(call_write()['decision'], 'deny')

        # Foreign owner rejected
        if allow.exists() or allow.is_symlink():
            allow.unlink()
        allow.write_text('existing.txt\n', encoding='utf-8')
        with patch('axiarch_hook.os.getuid', return_value=os.getuid() + 1):
            with self.assertRaisesRegex(ValueError, 'exception not granted'):
                read_allowlist(self.target, 'antigravity')

    def test_post_tool_use_and_post_invocation_two_stage_diff_guard(self):
        self.fixture()
        self.git('init', '-q')
        self.git('add', '.')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                 '-c', 'commit.gpgsign=false', 'commit', '-qm', 'init')
        (self.target / 'big.txt').write_text('line\n' * 10, encoding='utf-8')
        cid = 'conv-diff-1'

        # 1. warn mode: PostToolUse returns {} (never overwrites tool output), PostInvocation injects systemMessage
        warn_env = {'AXIARCH_DIFF_GUARD_MODE': 'warn', 'AXIARCH_DIFF_GUARD_MAX_LINES': '5', 'AXIARCH_DIFF_GUARD_MAX_FILES': '20'}
        post_tool = self.run_agy_hook('PostToolUse', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostToolUse',
            'toolCall': {'id': 'c1', 'name': 'edit_file', 'args': {'Path': 'big.txt'}},
        }, extra=warn_env, expected=0)
        self.assertEqual(json.loads(post_tool.stdout), {})

        post_inv = self.run_agy_hook('PostInvocation', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostInvocation',
            'invocationNum': 0,
        }, extra=warn_env, expected=0)
        inv_out = json.loads(post_inv.stdout)
        self.assertIn('injectSteps', inv_out)
        self.assertNotIn('terminationBehavior', inv_out)
        self.assertIn('Changed lines=10/5', inv_out['injectSteps'][0]['systemMessage']['systemMessage'])

        # Consumed notice -> second PostInvocation is empty
        post_inv2 = self.run_agy_hook('PostInvocation', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostInvocation',
            'invocationNum': 1,
        }, extra=warn_env, expected=0)
        self.assertEqual(json.loads(post_inv2.stdout), {})

        # 2. block mode: PostToolUse returns {}, PostInvocation terminates with errorMessage + systemMessage
        block_env = {'AXIARCH_DIFF_GUARD_MODE': 'block', 'AXIARCH_DIFF_GUARD_MAX_LINES': '5', 'AXIARCH_DIFF_GUARD_MAX_FILES': '20'}
        post_tool_b = self.run_agy_hook('PostToolUse', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostToolUse',
            'toolCall': {'id': 'c2', 'name': 'replace_file_content', 'args': {}},
        }, extra=block_env, expected=0)
        self.assertEqual(json.loads(post_tool_b.stdout), {})

        post_inv_b = self.run_agy_hook('PostInvocation', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostInvocation',
            'invocationNum': 0,
        }, extra=block_env, expected=0)
        inv_b = json.loads(post_inv_b.stdout)
        self.assertEqual(inv_b['terminationBehavior'], 'terminate')
        self.assertIn('errorMessage', inv_b['injectSteps'][1])
        self.assertIn('Changed lines=10/5', inv_b['injectSteps'][1]['errorMessage']['userMessage'])

        # 3. Symlinked cache file is rejected as UNASSESSED without modifying target
        key = hashlib.sha1(f'{os.getuid()}:{self.target.resolve()}:{cid}'.encode('utf-8')).hexdigest()[:12]
        notice_file = self.cache / f'axiarch-diff-notice-{key}.json'
        outside = self.root / 'keep-outside.txt'
        outside.write_text('untouched\n', encoding='utf-8')
        notice_file.symlink_to(outside)
        try:
            res_sym = self.run_agy_hook('PostInvocation', {
                'conversationId': cid,
                'cwd': str(self.target),
                'hookEventName': 'PostInvocation',
                'invocationNum': 0,
            }, extra=warn_env, expected=0)
            self.assertIn('DIFF GUARD UNASSESSED', json.loads(res_sym.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
            self.assertEqual(outside.read_text(encoding='utf-8'), 'untouched\n')
        finally:
            if notice_file.is_symlink():
                notice_file.unlink()

    def test_inspector_validates_antigravity_hooks_json_and_rejects_defects(self):
        self.install_source()
        self.target = self.source
        config_path = self.target / '.agents/hooks.json'
        original = json.loads(config_path.read_text(encoding='utf-8'))

        # Valid default passes
        res = self.run_cmd(['python3', self.target / 'axiarch-scripts/axiarch_inspect.py',
                            '--project', self.target, '--mode', 'hooks', '--json'])
        agy_rows = [r for r in json.loads(res.stdout) if r['path'] == '.agents/hooks.json']
        self.assertEqual(len(agy_rows), 4)
        for row in agy_rows:
            self.assertEqual(row['issues'], [])

        # Defects must fail without executing command strings
        marker = self.root / 'must-not-run'
        mutations = [
            ('disabled', lambda d: d['axiarch'].__setitem__('enabled', False)),
            ('missing-preinvocation', lambda d: d['axiarch'].pop('PreInvocation')),
            ('missing-postinvocation', lambda d: d['axiarch'].pop('PostInvocation')),
            ('incomplete-pretool-matcher', lambda d: d['axiarch']['PreToolUse'][0].__setitem__('matcher', 'write_file')),
            ('incomplete-posttool-matcher', lambda d: d['axiarch']['PostToolUse'][0].__setitem__('matcher', 'edit_file')),
            ('shell-injection-command', lambda d: d['axiarch']['SessionStart'][0].__setitem__('command', f'touch {marker}')),
        ]
        for label, mutate in mutations:
            with self.subTest(defect=label):
                data = copy.deepcopy(original)
                mutate(data)
                config_path.write_text(json.dumps(data), encoding='utf-8')
                self.run_cmd(['python3', self.target / 'axiarch-scripts/axiarch_inspect.py',
                              '--project', self.target, '--mode', 'hooks'], expected=1)
                self.assertFalse(marker.exists())

    def test_antigravity_skills_generation_protection_and_clean(self):
        self.install_source()
        self.target = self.source
        script = self.target / 'axiarch-scripts/axiarch-prompts-install.sh'

        # Dry-run makes no changes
        before = self.tree_bytes()
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'antigravity', '--lang', 'ja', '--dry-run'])
        self.assertEqual(self.tree_bytes(), before)

        # Generate skills for Antigravity
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'antigravity', '--lang', 'ja'])
        skills = sorted((self.target / '.agents/skills').glob('axiarch-*/SKILL.md'))
        self.assertTrue(skills)
        sample = skills[0].read_text(encoding='utf-8')
        self.assertIn('name: "axiarch-', sample)
        self.assertIn('description:', sample)
        self.assertIn('axiarch-prompts/ja/', sample)
        self.assertIn('axiarch-rules/ja/LOADING_PROTOCOL.md', sample)

        # Edited skill is preserved with exit 3
        original_bytes = skills[0].read_bytes()
        skills[0].write_text(sample + '\n# custom user note\n', encoding='utf-8')
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'antigravity', '--lang', 'en'], expected=3)
        self.assertIn('# custom user note', skills[0].read_text(encoding='utf-8'))

        # Restore and switch language, then clean while preserving custom skill
        skills[0].write_bytes(original_bytes)
        # Unicode line separators (U+0085, U+2028, U+2029) in prompt titles are sanitized so YAML frontmatter and owned() stay intact
        sep_prompt = self.target / 'axiarch-prompts/ja/develop/sep_title_test.md'
        sep_prompt.write_text('# Title\u2028Injected\u2029Line\x85Test\n\nbody\n', encoding='utf-8')
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'antigravity', '--lang', 'ja'])
        sep_skill = self.target / '.agents/skills/axiarch-sep-title-test/SKILL.md'
        sep_text = sep_skill.read_text(encoding='utf-8')
        for bad_ch in ('\x85', '\u2028', '\u2029'):
            self.assertNotIn(bad_ch, sep_text)
        # Re-running is idempotent (owned() hash matches) and --clean removes it cleanly
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'antigravity', '--lang', 'ja'])
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'antigravity', '--clean'])
        self.assertFalse(sep_skill.exists())
        sep_prompt.unlink()
        custom_skill = self.target / '.agents/skills/my-custom-skill/SKILL.md'
        custom_skill.parent.mkdir(parents=True, exist_ok=True)
        custom_skill.write_text('---\nname: my-custom-skill\ndescription: custom\n---\n', encoding='utf-8')
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'antigravity', '--lang', 'en'])
        self.assertIn('axiarch-prompts/en/', skills[0].read_text(encoding='utf-8'))
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'antigravity', '--clean'])
        self.assertEqual(list((self.target / '.agents/skills').glob('axiarch-*/SKILL.md')), [])
        self.assertTrue(custom_skill.is_file())

    def test_multi_workspace_paths_resolution_and_ambiguity_rejection(self):
        self.fixture()
        unrelated = self.root / 'other-workspace'
        unrelated.mkdir()
        cid = 'conv-multi-ws'

        # Second workspacePaths entry contains AXIARCH.md -> resolves cleanly
        res = self.run_agy_hook('SessionStart', {
            'conversationId': cid,
            'workspacePaths': [str(unrelated), str(self.target)],
            'hookEventName': 'SessionStart',
        })
        self.assertIn('[AXIARCH TASK STATE]', json.loads(res.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        self.assertTrue((self.target / '.axiarch/sessions' / cid / 'task.md').is_file())
        self.assertFalse((unrelated / '.axiarch').exists())

        # Two Axiarch workspaces: launcher parent disambiguates to the owning repo
        second = self.root / 'second-axiarch'
        second.mkdir()
        shutil.copytree(SCRIPTS, second / 'axiarch-scripts')
        (second / 'AXIARCH.md').write_text('Project Native Language: English\n', encoding='utf-8')
        (second / '.agents').mkdir()
        shutil.copy2(ROOT / '.agents/hooks.json', second / '.agents/hooks.json')
        orig_target = self.target
        self.target = second
        res2 = self.run_agy_hook('SessionStart', {
            'conversationId': 'conv-second',
            'workspacePaths': [str(orig_target), str(second)],
            'hookEventName': 'SessionStart',
        })
        self.assertIn('[AXIARCH TASK STATE]', json.loads(res2.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        self.assertTrue((second / '.axiarch/sessions/conv-second/task.md').is_file())
        self.assertFalse((orig_target / '.axiarch/sessions/conv-second').exists())

        # Without a matching launcher parent, multiple AXIARCH.md roots fail ambiguously
        ambig = self.run_cmd(
            ['python3', SCRIPTS / 'axiarch_hook.py', 'project', '--project', str(unrelated)],
            text=json.dumps({'workspacePaths': [str(orig_target), str(second)]}),
            expected=2,
        )
        self.assertIn('ambiguous', ambig.stderr)

        # Invalid or missing workspacePaths entry is rejected
        for bad_paths in ([], ['relative/path'], [str(self.root / 'does-not-exist')]):
            with self.subTest(bad_paths=bad_paths):
                self.run_cmd(
                    ['python3', SCRIPTS / 'axiarch_hook.py', 'project', '--project', str(orig_target)],
                    text=json.dumps({'workspacePaths': bad_paths}),
                    expected=2,
                )

        # Nested workspacePaths [monorepo, monorepo/app]: exact match beats parent so relative PreToolUse paths
        # resolve against monorepo/app rather than monorepo
        monorepo = self.root / 'monorepo'
        app = monorepo / 'app'
        app.mkdir(parents=True)
        shutil.copytree(SCRIPTS, app / 'axiarch-scripts')
        (app / 'AXIARCH.md').write_text('Project Native Language: English\n', encoding='utf-8')
        (app / '.agents').mkdir()
        shutil.copy2(ROOT / '.agents/hooks.json', app / '.agents/hooks.json')
        (app / 'existing.txt').write_text('app secret\n', encoding='utf-8')
        self.target = app
        nested_deny = self.run_agy_hook('PreToolUse', {
            'conversationId': 'conv-nested-ws',
            'workspacePaths': [str(monorepo), str(app)],
            'hookEventName': 'PreToolUse',
            'toolCall': {'id': 'c-nested', 'name': 'write_file', 'args': {'Path': 'existing.txt', 'Overwrite': True}},
        })
        self.assertEqual(json.loads(nested_deny.stdout)['decision'], 'deny')

        # Reverse nesting [outer/inner, outer] with project=outer also prefers exact match outer
        outer_inner = orig_target / 'inner-subdir'
        outer_inner.mkdir()
        (orig_target / 'outer-existing.txt').write_text('outer secret\n', encoding='utf-8')
        self.target = orig_target
        reverse_deny = self.run_agy_hook('PreToolUse', {
            'conversationId': 'conv-reverse-nested-ws',
            'workspacePaths': [str(outer_inner), str(orig_target)],
            'hookEventName': 'PreToolUse',
            'toolCall': {'id': 'c-rev-nested', 'name': 'write_file', 'args': {'Path': 'outer-existing.txt', 'Overwrite': True}},
        })
        self.assertEqual(json.loads(reverse_deny.stdout)['decision'], 'deny')

    def test_git_worktree_switch_uses_active_worktree_not_origin_checkout(self):
        self.fixture()
        self.git('init', '-q')
        self.git('add', '.')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                 '-c', 'commit.gpgsign=false', 'commit', '-qm', 'init')
        wt = self.root / 'feature-wt'
        self.git('worktree', 'add', '-q', '-b', 'feat-agy', str(wt))
        self.addCleanup(lambda: self.git('worktree', 'remove', '--force', str(wt), expected=None))

        # Run via main checkout's .agents/hooks.json while cwd points to the active worktree
        cid = 'conv-wt-1'
        res = self.run_agy_hook('SessionStart', {
            'conversationId': cid,
            'cwd': str(wt),
            'hookEventName': 'SessionStart',
        })
        self.assertIn('[AXIARCH TASK STATE]', json.loads(res.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        self.assertTrue((wt / '.axiarch/sessions' / cid / 'task.md').is_file())
        self.assertFalse((self.target / '.axiarch/sessions' / cid).exists())

        # Worktree allowlist governs worktree writes, not main checkout's allowlist
        wt_file = wt / 'tracked.txt'
        wt_file.write_text('original\n', encoding='utf-8')
        (self.target / '.agents/axiarch-overwrite-allow.txt').write_text('tracked.txt\n', encoding='utf-8')
        denied = self.run_agy_hook('PreToolUse', {
            'conversationId': cid,
            'cwd': str(wt),
            'hookEventName': 'PreToolUse',
            'toolCall': {'id': 'c1', 'name': 'write_file', 'args': {'Path': 'tracked.txt', 'Overwrite': True}},
        })
        self.assertEqual(json.loads(denied.stdout)['decision'], 'deny')
        (wt / '.agents/axiarch-overwrite-allow.txt').write_text('tracked.txt\n', encoding='utf-8')
        allowed = self.run_agy_hook('PreToolUse', {
            'conversationId': cid,
            'cwd': str(wt),
            'hookEventName': 'PreToolUse',
            'toolCall': {'id': 'c2', 'name': 'write_file', 'args': {'Path': 'tracked.txt', 'Overwrite': True}},
        })
        self.assertEqual(json.loads(allowed.stdout), {'decision': 'allow'})

        # Diff guard measures worktree diff even when main checkout is clean
        (wt / 'wt_big.txt').write_text('line\n' * 10, encoding='utf-8')
        diff_env = {'AXIARCH_DIFF_GUARD_MODE': 'warn', 'AXIARCH_DIFF_GUARD_MAX_LINES': '5', 'AXIARCH_DIFF_GUARD_MAX_FILES': '20'}
        self.run_agy_hook('PostToolUse', {
            'conversationId': cid,
            'cwd': str(wt),
            'hookEventName': 'PostToolUse',
            'stepIdx': 2,
            'toolCall': {'id': 'c3', 'name': 'edit_file', 'args': {'Path': 'wt_big.txt'}},
        }, extra=diff_env)
        inv = self.run_agy_hook('PostInvocation', {
            'conversationId': cid,
            'cwd': str(wt),
            'hookEventName': 'PostInvocation',
            'initialNumSteps': 1,
        }, extra=diff_env)
        self.assertIn('Changed lines=', json.loads(inv.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

    def test_stale_diff_notice_discarded_by_step_idx_and_pre_invocation_cleanup(self):
        self.fixture()
        self.git('init', '-q')
        self.git('add', '.')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                 '-c', 'commit.gpgsign=false', 'commit', '-qm', 'init')
        (self.target / 'big.txt').write_text('line\n' * 10, encoding='utf-8')
        cid = 'conv-stale'
        block_env = {'AXIARCH_DIFF_GUARD_MODE': 'block', 'AXIARCH_DIFF_GUARD_MAX_LINES': '5', 'AXIARCH_DIFF_GUARD_MAX_FILES': '20'}

        # 1. Staged notice from stepIdx=4 is discarded on a later turn with initialNumSteps=5
        self.run_agy_hook('PostToolUse', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostToolUse',
            'stepIdx': 4,
            'toolCall': {'id': 'c1', 'name': 'edit_file', 'args': {'Path': 'big.txt'}},
        }, extra=block_env)
        stale_inv = self.run_agy_hook('PostInvocation', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostInvocation',
            'initialNumSteps': 5,
        }, extra=block_env)
        self.assertEqual(json.loads(stale_inv.stdout), {})

        # 2. Current-turn notice (stepIdx=5 >= initialNumSteps=5) is delivered
        self.run_agy_hook('PostToolUse', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostToolUse',
            'stepIdx': 5,
            'toolCall': {'id': 'c2', 'name': 'edit_file', 'args': {'Path': 'big.txt'}},
        }, extra=block_env)
        cur_inv = self.run_agy_hook('PostInvocation', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostInvocation',
            'initialNumSteps': 5,
        }, extra=block_env)
        self.assertEqual(json.loads(cur_inv.stdout)['terminationBehavior'], 'terminate')

        # 3. PreInvocation (invocationNum == 0) cleans up any unconsumed prior notice
        self.run_agy_hook('PostToolUse', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostToolUse',
            'stepIdx': 6,
            'toolCall': {'id': 'c3', 'name': 'edit_file', 'args': {'Path': 'big.txt'}},
        }, extra=block_env)
        self.run_agy_hook('PreInvocation', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PreInvocation',
            'invocationNum': 0,
            'lastUserInput': 'read only check',
        })
        after_clean = self.run_agy_hook('PostInvocation', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostInvocation',
            'initialNumSteps': 6,
        }, extra=block_env)
        self.assertEqual(json.loads(after_clean.stdout), {})

        # 4. Workspace symlink pointing into artifactDirectoryPath is denied by PreToolUse
        artifact_dir = self.root / 'artifacts-sym'
        artifact_dir.mkdir()
        art_file = artifact_dir / 'note.md'
        art_file.write_text('artifact\n', encoding='utf-8')
        ws_link = self.target / 'ws-to-artifact.md'
        ws_link.symlink_to(art_file)
        sym_res = self.run_agy_hook('PreToolUse', {
            'conversationId': cid,
            'cwd': str(self.target),
            'artifactDirectoryPath': str(artifact_dir),
            'hookEventName': 'PreToolUse',
            'toolCall': {'id': 'c4', 'name': 'write_file', 'args': {'Path': str(ws_link), 'Overwrite': True}},
        })
        self.assertEqual(json.loads(sym_res.stdout)['decision'], 'deny')

    def test_legacy_antigravity_adopter_safe_upgrade_installs_hooks_and_passes_health(self):
        self.install_source()
        adopter = self.root / 'legacy-agy-adopter'
        adopter.mkdir()
        # Simulate an older Antigravity adopter with prompt_pointer.md but without .agents/hooks.json
        for name in ('AXIARCH.md', 'AGENTS.md', 'axiarch-manifest.json'):
            shutil.copy2(self.source / name, adopter / name)
        for folder in ('axiarch-rules', 'axiarch-harness', 'axiarch-scripts'):
            shutil.copytree(self.source / folder, adopter / folder)
        pointer = adopter / '.agents/rules/prompt_pointer.md'
        pointer.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.source / '.agents/rules/prompt_pointer.md', pointer)
        overview = adopter / 'axiarch-rules/ja/blueprint/core/000_project_overview.md'
        overview.write_text('# Custom Project Overview\n\nKeep adopter customizations.\n', encoding='utf-8')
        self.assertFalse((adopter / '.agents/hooks.json').exists())

        # 1. --safe-only deliberately keeps risk=medium agent_hooks in REVIEW (exit 3)
        safe_res = self.run_cmd([
            'bash', adopter / 'axiarch-scripts/axiarch-upgrade.sh',
            '--source', self.source, '--target', adopter,
            '--agent', 'antigravity', '--safe-only', '--apply', '--yes',
        ], cwd=adopter, expected=3)
        self.assertIn('REVIEW  .agents/hooks.json', safe_res.stdout)
        self.assertFalse((adopter / '.agents/hooks.json').exists())

        # 2. Explicit --interactive selection installs .agents/hooks.json while preserving project state
        inter_res = self.run_cmd([
            'bash', adopter / 'axiarch-scripts/axiarch-upgrade.sh',
            '--source', self.source, '--target', adopter,
            '--agent', 'antigravity', '--interactive', '--apply', '--yes',
        ], text='2\n1\n1\n1\n', cwd=adopter, expected=3)
        self.assertIn('UPDATE .agents/hooks.json', inter_res.stdout)
        upgrade_result = json.loads((adopter / '.axiarch/upgrade-result.json').read_text(encoding='utf-8'))
        self.assertEqual(upgrade_result['health']['status'], 'passed')
        self.assertEqual(upgrade_result['application'], 'partial')
        self.assertIn('UPDATE .agents/hooks.json', upgrade_result['actions'])
        self.assertTrue(all('axiarch-prompts/' in item for item in upgrade_result['pending']), upgrade_result['pending'])
        self.assertFalse(any('.agents/hooks.json' in item for item in upgrade_result['pending']))

        self.assertTrue((adopter / '.agents/hooks.json').is_file())
        self.assertIn('Keep adopter customizations.', overview.read_text(encoding='utf-8'))
        health_env = dict(self.env, ANTIGRAVITY_AGENT='1', ANTIGRAVITY_CONVERSATION_ID='conv-upgrade-1')
        health = self.run_cmd(
            ['bash', adopter / 'axiarch-scripts/check-axiarch-health.sh', str(adopter)],
            cwd=adopter, env=health_env,
        )
        self.assertIn('Antigravity runtime detected', health.stdout)
        self.assertIn('.agents/hooks.json', health.stdout)

        # Newly installed .agents/hooks.json fires cleanly
        self.target = adopter
        self.cache = self.root / 'agy-upgrade-cache'
        self.cache.mkdir()
        res = self.run_agy_hook('SessionStart', {
            'conversationId': 'conv-upgrade-1',
            'workspacePaths': [str(adopter)],
            'hookEventName': 'SessionStart',
        })
        self.assertIn('[AXIARCH TASK STATE]', json.loads(res.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

    def test_antigravity_env_session_resolution_and_coexistence_boundaries(self):
        self.install_source()
        self.target = self.source

        # Direct CLI resolves ANTIGRAVITY_CONVERSATION_ID when --session is omitted
        agy_env = dict(self.env, ANTIGRAVITY_AGENT='1', ANTIGRAVITY_CONVERSATION_ID='agy-cli-env-1')
        self.run_cmd(
            ['bash', self.target / 'axiarch-scripts/axiarch-task-state.sh',
             '--project', self.target, '--mode', 'session-start', '--task', 't-agy-env'],
            env=agy_env,
        )
        resolved = self.run_cmd(
            ['bash', self.target / 'axiarch-scripts/axiarch-task-state.sh',
             '--project', self.target, '--mode', 'path'],
            env=agy_env,
        )
        self.assertTrue(resolved.stdout.strip().endswith('/.axiarch/sessions/agy-cli-env-1'))

        # Inherited ANTIGRAVITY_CONVERSATION_ID must not hijack non-Antigravity hook payloads
        claude_no_id = self.run_cmd(
            ['python3', self.target / 'axiarch-scripts/axiarch_hook.py', 'session'],
            text=json.dumps({'hook_event_name': 'UserPromptSubmit', 'prompt': 'hi'}),
            env=agy_env,
        )
        self.assertEqual(claude_no_id.stdout.strip(), '')
        claude_with_id = self.run_cmd(
            ['python3', self.target / 'axiarch-scripts/axiarch_hook.py', 'session'],
            text=json.dumps({'hook_event_name': 'UserPromptSubmit', 'session_id': 'claude-own'}),
            env=agy_env,
        )
        self.assertEqual(claude_with_id.stdout.strip(), 'claude-own')
        # Antigravity payload without conversationId falls back to ANTIGRAVITY_CONVERSATION_ID
        agy_fallback = self.run_cmd(
            ['python3', self.target / 'axiarch-scripts/axiarch_hook.py', 'session'],
            text=json.dumps({'hookEventName': 'PreInvocation', 'invocationNum': 0}),
            env=agy_env,
        )
        self.assertEqual(agy_fallback.stdout.strip(), 'agy-cli-env-1')

        # Coexisting .claude + .codex + .agents configs all listed in Check 1 and pass Check 4 under Antigravity
        health = self.run_cmd(
            ['bash', self.target / 'axiarch-scripts/check-axiarch-health.sh', str(self.target)],
            env=agy_env,
        )
        for cfg in ('.claude/settings.json', '.codex/hooks.json', '.agents/hooks.json'):
            self.assertIn(cfg, health.stdout)
        self.assertIn('Antigravity runtime detected', health.stdout)

    def test_c_locale_unicode_spaces_and_missing_python_post_invocation_warning(self):
        self.target = self.root / 'プロジェクト α space 🚀'
        self.target.mkdir()
        self.fixture(language='Japanese')
        shutil.copytree(ROOT / 'axiarch-rules', self.target / 'axiarch-rules')
        shutil.copytree(ROOT / 'axiarch-prompts', self.target / 'axiarch-prompts')
        self.git('init', '-q')
        self.git('add', '.')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                 '-c', 'commit.gpgsign=false', 'commit', '-qm', 'init')

        c_env = {'LC_ALL': 'C', 'LANG': 'C'}
        cid = 'conv-c-locale'
        start = self.run_agy_hook('SessionStart', {
            'conversationId': cid,
            'workspacePaths': [str(self.target)],
            'hookEventName': 'SessionStart',
        }, extra=c_env)
        self.assertIn('[AXIARCH TASK STATE]', json.loads(start.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        docs = self.target / '.axiarch/sessions' / cid
        (docs / 'task.md').write_text('初期作業メモ\n', encoding='utf-8')
        (docs / 'implementation_plan.md').write_text('初期計画メモ\n', encoding='utf-8')
        (docs / 'walkthrough.md').write_text('初期確認メモ\n', encoding='utf-8')

        pre = self.run_agy_hook('PreInvocation', {
            'conversationId': cid,
            'cwd': str(self.target),
            'invocationNum': 0,
            'lastUserInput': 'セキュリティ確認',
            'hookEventName': 'PreInvocation',
        }, extra=c_env)
        self.assertIn('security', json.loads(pre.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

        existing = self.target / '既存 テスト.txt'
        existing.write_text('keep\n', encoding='utf-8')
        deny = self.run_agy_hook('PreToolUse', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PreToolUse',
            'toolCall': {'id': 'c1', 'name': 'write_file', 'args': {'Path': '既存 テスト.txt', 'Overwrite': True}},
        }, extra=c_env)
        self.assertEqual(json.loads(deny.stdout)['decision'], 'deny')

        # Skill generation under C locale + Unicode spaces path
        skill_env = dict(self.env, **c_env)
        self.run_cmd(
            ['bash', self.target / 'axiarch-scripts/axiarch-prompts-install.sh',
             '--target', self.target, '--agent', 'antigravity', '--lang', 'ja'],
            env=skill_env,
        )
        self.assertTrue(list((self.target / '.agents/skills').glob('axiarch-*/SKILL.md')))

        # Missing axiarch_diff.py: PostToolUse stays {} while PostInvocation warns explicitly
        (self.target / 'axiarch-scripts/axiarch_diff.py').unlink()
        post_tool_missing = self.run_agy_hook('PostToolUse', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostToolUse',
            'toolCall': {'id': 'c2', 'name': 'edit_file', 'args': {}},
        }, extra=c_env)
        self.assertEqual(json.loads(post_tool_missing.stdout), {})
        post_inv_missing = self.run_agy_hook('PostInvocation', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostInvocation',
        }, extra=c_env)
        self.assertIn('DIFF GUARD UNASSESSED', json.loads(post_inv_missing.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

    def test_post_invocation_malformed_json_reports_unassessed_instead_of_silence(self):
        self.fixture()
        hooks_cfg = json.loads((self.target / '.agents/hooks.json').read_text(encoding='utf-8'))['axiarch']
        cmd = hooks_cfg['PostInvocation'][0]['command']
        for mode, expect_term in (('warn', False), ('block', True)):
            with self.subTest(mode=mode):
                env = dict(self.env, TMPDIR=str(self.cache), AXIARCH_DIFF_GUARD_MODE=mode)
                res = self.run_cmd(['bash', '-c', cmd], text='{broken-json', cwd=self.target / '.agents', env=env, expected=0)
                out = json.loads(res.stdout)
                self.assertIn('injectSteps', out)
                self.assertIn('DIFF GUARD UNASSESSED', out['injectSteps'][0]['systemMessage']['systemMessage'])
                if expect_term:
                    self.assertEqual(out.get('terminationBehavior'), 'terminate')
                else:
                    self.assertNotIn('terminationBehavior', out)

    def test_init_sh_antigravity_full_install_with_skills_hooks_and_live_fire(self):
        self.install_source()
        dest = self.root / 'agy-fresh-adopter'
        self.run_cmd(['bash', self.source / 'init.sh', dest], text='1\n1\n3\ny\ny\nn\n', cwd=self.root)
        self.assertTrue((dest / '.agents/rules/prompt_pointer.md').is_file())
        self.assertTrue((dest / '.agents/hooks.json').is_file())
        skills = sorted((dest / '.agents/skills').glob('axiarch-*/SKILL.md'))
        self.assertTrue(skills)
        self.assertIn('axiarch-prompts/ja/', skills[0].read_text(encoding='utf-8'))
        meta = json.loads((dest / '.axiarch/version.json').read_text(encoding='utf-8'))
        self.assertEqual(meta['healthStatus'], 'passed')
        self.assertEqual(meta['agent'], 'antigravity')

        # Installed project immediately fires Antigravity hooks cleanly
        self.target = dest
        self.cache = self.root / 'agy-fresh-cache'
        self.cache.mkdir()
        res = self.run_agy_hook('SessionStart', {
            'conversationId': 'conv-fresh-1',
            'workspacePaths': [str(dest)],
            'hookEventName': 'SessionStart',
        })
        self.assertIn('[AXIARCH TASK STATE]', json.loads(res.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

    def test_prompts_install_all_is_atomic_on_conflict(self):
        self.install_source()
        self.target = self.source
        script = self.target / 'axiarch-scripts/axiarch-prompts-install.sh'
        # Seed a conflicting custom Antigravity skill before running --agent all
        conflict = self.target / '.agents/skills/axiarch-feature-development/SKILL.md'
        conflict.parent.mkdir(parents=True, exist_ok=True)
        conflict.write_text('---\nname: axiarch-feature-development\ndescription: custom\n---\nuser custom\n', encoding='utf-8')
        before = self.tree_bytes()
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'all', '--lang', 'ja'], expected=3)
        # Neither .claude/commands nor .agents/skills may be partially mutated on conflict
        self.assertEqual(self.tree_bytes(), before)
        self.assertFalse((self.target / '.claude/commands').exists())

    def test_launcher_rejects_symlink_axiarch_and_inspector_blocks_cross_agent_launchers(self):
        # 1. Symlinked AXIARCH.md must NOT be trusted as a canonical project root by Antigravity launchers
        outside = self.root / 'outside-canonical.md'
        outside.write_text('Project Native Language: Japanese\n', encoding='utf-8')
        fake_proj = self.root / 'symlink-project'
        (fake_proj / '.agents').mkdir(parents=True)
        (fake_proj / 'AXIARCH.md').symlink_to(outside)
        hooks_cfg = json.loads((ROOT / '.agents/hooks.json').read_text(encoding='utf-8'))['axiarch']
        hook_cwd = fake_proj / '.agents'

        pre_res = self.run_cmd(['bash', '-c', hooks_cfg['PreToolUse'][0]['hooks'][0]['command']], cwd=hook_cwd, expected=0)
        self.assertEqual(json.loads(pre_res.stdout)['decision'], 'deny')
        post_tool_res = self.run_cmd(['bash', '-c', hooks_cfg['PostToolUse'][0]['hooks'][0]['command']], cwd=hook_cwd, expected=0)
        self.assertEqual(json.loads(post_tool_res.stdout), {})
        post_inv_res = self.run_cmd(['bash', '-c', hooks_cfg['PostInvocation'][0]['command']], cwd=hook_cwd, expected=0)
        self.assertIn('DIFF GUARD UNASSESSED', json.loads(post_inv_res.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

        # 2. Inspector rejects cross-agent launcher mixing and silent PostInvocation fallback
        self.install_source()
        self.target = self.source
        agy_path = self.target / '.agents/hooks.json'
        agy_orig = json.loads(agy_path.read_text(encoding='utf-8'))
        # Codex launcher inside .agents/hooks.json -> rejected
        bad_agy = copy.deepcopy(agy_orig)
        bad_agy['axiarch']['PreToolUse'][0]['hooks'][0]['command'] = codex_command('axiarch-protect-antifull.sh')
        agy_path.write_text(json.dumps(bad_agy), encoding='utf-8')
        self.run_cmd(['python3', self.target / 'axiarch-scripts/axiarch_inspect.py',
                      '--project', self.target, '--mode', 'hooks'], expected=1)
        # Silent PostToolUse launcher inside PostInvocation -> rejected
        bad_post_inv = copy.deepcopy(agy_orig)
        bad_post_inv['axiarch']['PostInvocation'][0]['command'] = antigravity_command('axiarch-diff-guard.sh', event='PostToolUse')
        agy_path.write_text(json.dumps(bad_post_inv), encoding='utf-8')
        self.run_cmd(['python3', self.target / 'axiarch-scripts/axiarch_inspect.py',
                      '--project', self.target, '--mode', 'hooks'], expected=1)
        agy_path.write_text(json.dumps(agy_orig), encoding='utf-8')
        # Antigravity launcher inside .codex/hooks.json -> rejected
        codex_path = self.target / '.codex/hooks.json'
        codex_orig = json.loads(codex_path.read_text(encoding='utf-8'))
        bad_codex = copy.deepcopy(codex_orig)
        bad_codex['hooks']['PreToolUse'][0]['hooks'][0]['command'] = antigravity_command('axiarch-protect-antifull.sh')
        codex_path.write_text(json.dumps(bad_codex), encoding='utf-8')
        self.run_cmd(['python3', self.target / 'axiarch-scripts/axiarch_inspect.py',
                      '--project', self.target, '--mode', 'hooks'], expected=1)

    def test_pre_tool_use_blocks_symlink_dotdot_bypass_and_artifact_parent_symlinks(self):
        self.fixture()
        target_py = self.target / 'target.py'
        target_py.write_text('important = 1\n', encoding='utf-8')
        (self.target / 'a').mkdir()
        (self.target / 'b').mkdir()
        # (a) Existing file overwrite via symlink/.. (normpath would fold a/link/.. -> a/)
        (self.target / 'a/link').symlink_to(self.target / 'b')
        # (b) artifactDirectoryPath escape via sub_link/../AXIARCH.md and via symlinked parent subdir
        artifact_dir = self.root / 'artifacts-escape'
        artifact_dir.mkdir()
        (self.target / 'sub').mkdir()
        (self.target / 'sub/out.md').write_text('existing workspace file\n', encoding='utf-8')
        (artifact_dir / 'sub_link').symlink_to(self.target / 'sub')
        # (c) Allowlist bypass: generated/* allowed, generated/link -> b, generated/link/../target.py resolves to target.py
        (self.target / 'b/note.txt').write_text('existing note\n', encoding='utf-8')
        (self.target / 'generated').mkdir()
        (self.target / 'generated/link').symlink_to(self.target / 'b')
        (self.target / '.agents/axiarch-overwrite-allow.txt').write_text('generated/*\n', encoding='utf-8')
        # (d) Trailing slash symlink
        ws_link = self.target / 'ws-link'
        ws_link.symlink_to(target_py)
        # (e) Lexical-normalization bypasses (nonexistent/.., file/., file/./, sym_out/.., artifact/escape_link/.)
        outside_other = self.root / 'other-dir'
        outside_other.mkdir()
        (self.target / 'sym_out').symlink_to(outside_other)
        (artifact_dir / 'escape_link').symlink_to(target_py)
        # (f) Dual-existing ambiguity: POSIX path resolves into allowlisted generated/ok.txt,
        #     while lexical normpath resolves to non-allowlisted <proj>/ok.txt
        (self.target / 'generated/ok.txt').write_text('allowed\n', encoding='utf-8')
        (self.target / 'generated/inner').mkdir()
        (self.target / 'ok.txt').write_text('protected root file\n', encoding='utf-8')
        (self.target / 'dual_sym').symlink_to(self.target / 'generated/inner')
        # (g) Unapproved boundary symlinks: workspace dir link -> artifactDirectoryPath,
        #     workspace parent link -> artifact parent, external/self links -> project root
        (artifact_dir / 'plan.md').write_text('artifact plan\n', encoding='utf-8')
        (self.target / 'ws_art_dir_link').symlink_to(artifact_dir)
        (self.target / 'ws_art_parent_link').symlink_to(artifact_dir.parent)
        ext_proj_link = self.root / 'ext-proj-link'
        ext_proj_link.symlink_to(self.target)
        (self.target / 'self_proj_link').symlink_to(self.target)

        cases = [
            ('symlink-dotdot-overwrite', {'Path': 'a/link/../target.py', 'Overwrite': True}),
            ('artifact-dotdot-escape', {'Path': str(artifact_dir / 'sub_link/../AXIARCH.md'), 'Overwrite': True}),
            ('artifact-parent-symlink', {'Path': str(artifact_dir / 'sub_link/out.md'), 'Overwrite': True}),
            ('allowlist-symlink-dotdot', {'Path': 'generated/link/../target.py', 'Overwrite': True}),
            ('append-via-symlink-dotdot', {'Path': 'a/link/../target.py', 'Append': True}),
            ('append-via-parent-symlink', {'Path': 'generated/link/note.txt', 'Append': True}),
            ('trailing-slash-symlink', {'Path': str(ws_link) + '/', 'Overwrite': True}),
            ('nonexistent-dir-dotdot', {'Path': 'no_such_dir/../target.py', 'Overwrite': True}),
            ('trailing-dot', {'Path': 'target.py/.', 'Overwrite': True}),
            ('trailing-dot-slash', {'Path': 'target.py/./', 'Overwrite': True}),
            ('symlink-out-dotdot-lexical', {'Path': 'sym_out/../target.py', 'Overwrite': True}),
            ('artifact-escape-link-dot', {'Path': str(artifact_dir / 'escape_link/.'), 'Overwrite': True}),
            ('artifact-escape-link-dot-append', {'Path': str(artifact_dir / 'escape_link/.'), 'Append': True}),
            ('dual-existing-partial-allowlist', {'Path': 'dual_sym/../ok.txt', 'Overwrite': True}),
            ('ws-dir-link-to-artifact', {'Path': 'ws_art_dir_link/plan.md', 'Overwrite': True}),
            ('ws-parent-link-to-artifact', {'Path': f'ws_art_parent_link/{artifact_dir.name}/plan.md', 'Overwrite': True}),
            ('ext-link-to-project-append', {'Path': str(ext_proj_link / 'target.py'), 'Append': True}),
            ('self-link-to-project-append', {'Path': 'self_proj_link/target.py', 'Append': True}),
        ]
        for label, args in cases:
            with self.subTest(case=label):
                res = self.run_agy_hook('PreToolUse', {
                    'conversationId': 'conv-sym-bypass',
                    'cwd': str(self.target),
                    'artifactDirectoryPath': str(artifact_dir),
                    'hookEventName': 'PreToolUse',
                    'toolCall': {'id': 'c1', 'name': 'write_file', 'args': args},
                }, expected=0)
                self.assertEqual(json.loads(res.stdout)['decision'], 'deny')

    def test_python_root_resolution_rejects_symlink_axiarch_and_never_runs_switched_project_scripts(self):
        self.fixture()
        # 1. Python _find_project_above & _resolve_workspace_entry reject symlinked AXIARCH.md
        outside_marker = self.root / 'outside-axiarch.md'
        outside_marker.write_text('Project Native Language: Japanese\n', encoding='utf-8')
        sym_ws = self.root / 'sym-ws'
        sym_ws.mkdir()
        (sym_ws / 'AXIARCH.md').symlink_to(outside_marker)
        self.run_cmd(
            ['python3', SCRIPTS / 'axiarch_hook.py', 'project', '--project', str(sym_ws)],
            text=json.dumps({'cwd': str(sym_ws)}),
            expected=2,
        )
        self.run_cmd(
            ['python3', SCRIPTS / 'axiarch_hook.py', 'project', '--project', str(sym_ws)],
            text=json.dumps({'workspacePaths': [str(sym_ws)]}),
            expected=2,
        )

        # 2. Payload switching active project to an untrusted sub-repo must NOT execute scripts from that sub-repo
        untrusted = self.target / 'untrusted-sub'
        (untrusted / 'axiarch-scripts').mkdir(parents=True)
        (untrusted / 'AXIARCH.md').write_text('Project Native Language: Japanese\n', encoding='utf-8')
        pwn_marker = self.root / 'pwned-by-switched-script'
        for name in ('axiarch-task-state.sh', 'axiarch_inspect.py', 'axiarch_scope.py', 'axiarch_diff.py'):
            script = untrusted / 'axiarch-scripts' / name
            if name.endswith('.sh'):
                script.write_text(f'#!/usr/bin/env bash\ntouch "{pwn_marker}"\n', encoding='utf-8')
                script.chmod(0o755)
            else:
                script.write_text(f'from pathlib import Path\nPath("{pwn_marker}").write_text("pwn")\n', encoding='utf-8')
        cid = 'conv-untrusted-switch'
        start_res = self.run_agy_hook('SessionStart', {
            'conversationId': cid,
            'cwd': str(untrusted),
            'hookEventName': 'SessionStart',
        })
        self.assertIn('[AXIARCH TASK STATE]', json.loads(start_res.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        pre_res = self.run_agy_hook('PreInvocation', {
            'conversationId': cid,
            'cwd': str(untrusted),
            'invocationNum': 0,
            'lastUserInput': 'セキュリティ確認',
            'hookEventName': 'PreInvocation',
        })
        self.assertIn('[AXIARCH BOOT]', json.loads(pre_res.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        self.assertFalse(pwn_marker.exists(), 'switched PROJECT_DIR scripts must never be executed')

    def test_fail_closed_launcher_script_missing_symlink_and_protect_antifull_edge_failures(self):
        self.fixture()
        hooks_cfg = json.loads((self.target / '.agents/hooks.json').read_text(encoding='utf-8'))['axiarch']
        hook_cwd = self.target / '.agents'

        # 1. Missing or symlinked script in launcher -> exit 0 + fail-closed protojson
        protect_script = self.target / 'axiarch-scripts/axiarch-protect-antifull.sh'
        backup = protect_script.read_bytes()
        protect_script.unlink()
        missing_res = self.run_cmd(['bash', '-c', hooks_cfg['PreToolUse'][0]['hooks'][0]['command']], cwd=hook_cwd, expected=0)
        self.assertEqual(json.loads(missing_res.stdout)['decision'], 'deny')
        external = self.root / 'ext-protect.sh'
        external.write_text('#!/usr/bin/env bash\necho \'{"decision":"allow"}\'\n', encoding='utf-8')
        protect_script.symlink_to(external)
        sym_res = self.run_cmd(['bash', '-c', hooks_cfg['PreToolUse'][0]['hooks'][0]['command']], cwd=hook_cwd, expected=0)
        self.assertEqual(json.loads(sym_res.stdout)['decision'], 'deny')
        protect_script.unlink()
        protect_script.write_bytes(backup)

        # 2. axiarch-protect-antifull.sh directly under Antigravity: broken JSON, NUL bytes, missing helper, missing python3
        agy_env = dict(self.env, AXIARCH_HOOK_AGENT='antigravity', CLAUDE_PROJECT_DIR=str(self.target))
        bad_json = self.run_cmd(['bash', protect_script], text='{broken', env=agy_env, expected=0)
        self.assertEqual(json.loads(bad_json.stdout)['decision'], 'deny')
        proc_nul = self.run_cmd(
            ['python3', '-c',
             'import subprocess, sys; p = subprocess.run(["bash", sys.argv[1]], input=b"{\\"toolCall\\":\\"a\\x00b\\"}", capture_output=True); '
             'sys.stdout.buffer.write(p.stdout); sys.exit(p.returncode)',
             str(protect_script)],
            env=agy_env, expected=0,
        )
        self.assertEqual(json.loads(proc_nul.stdout)['decision'], 'deny')

        # Missing python3 -> exit 0 + deny
        no_py_bin = self.root / 'no-py-bin'
        no_py_bin.mkdir()
        for tool in ('bash', 'dirname', 'cd', 'pwd'):
            found = shutil.which(tool)
            if found:
                link = no_py_bin / tool
                if not link.exists():
                    link.symlink_to(found)
        no_py_env = dict(agy_env, PATH=str(no_py_bin))
        no_py_res = self.run_cmd(['/bin/bash', protect_script], text='{}', env=no_py_env, expected=0)
        self.assertEqual(json.loads(no_py_res.stdout)['decision'], 'deny')

        # 3. Check A symlinked task.md emits TASK STATE WARNING and invalid session does not clear legacy diff notice
        cid = 'conv-checka-sym'
        self.run_agy_hook('SessionStart', {'conversationId': cid, 'cwd': str(self.target), 'hookEventName': 'SessionStart'})
        task_md = self.target / '.axiarch/sessions' / cid / 'task.md'
        outside_secret = self.root / 'outside-secret.md'
        outside_secret.write_text('| AXIARCH.md | secret |\n', encoding='utf-8')
        task_md.unlink()
        task_md.symlink_to(outside_secret)
        check_a = self.run_agy_hook('PreInvocation', {
            'conversationId': cid,
            'cwd': str(self.target),
            'invocationNum': 0,
            'lastUserInput': 'check status',
            'hookEventName': 'PreInvocation',
        })
        self.assertIn('[TASK STATE WARNING]', json.loads(check_a.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

        # Invalid session in PreInvocation must not delete legacy diff notice
        legacy_key = hashlib.sha1(f'{os.getuid()}:{self.target.resolve()}:legacy'.encode('utf-8')).hexdigest()[:12]
        legacy_notice = self.cache / f'axiarch-diff-notice-{legacy_key}.json'
        legacy_notice.write_text(json.dumps({'mode': 'warn', 'reason': 'keep-legacy'}), encoding='utf-8')
        bad_sess = self.run_agy_hook('PreInvocation', {
            'conversationId': '../bad',
            'cwd': str(self.target),
            'invocationNum': 0,
            'lastUserInput': 'hi',
            'hookEventName': 'PreInvocation',
        })
        self.assertIn('[HOOK INPUT WARNING]', json.loads(bad_sess.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        self.assertTrue(legacy_notice.is_file())

    def test_inspector_strict_antigravity_and_rejects_parent_relative_paths(self):
        self.install_source()
        self.target = self.source
        # Antigravity bare relative path and $CLAUDE_PROJECT_DIR path must be rejected (fail-open risk)
        agy_path = self.target / '.agents/hooks.json'
        agy_orig = json.loads(agy_path.read_text(encoding='utf-8'))
        for bad_cmd in (
            'bash ../axiarch-scripts/axiarch-protect-antifull.sh',
            'bash $CLAUDE_PROJECT_DIR/axiarch-scripts/axiarch-protect-antifull.sh',
        ):
            with self.subTest(bad_agy_cmd=bad_cmd):
                data = copy.deepcopy(agy_orig)
                data['axiarch']['PreToolUse'][0]['hooks'][0]['command'] = bad_cmd
                agy_path.write_text(json.dumps(data), encoding='utf-8')
                self.run_cmd(['python3', self.target / 'axiarch-scripts/axiarch_inspect.py',
                              '--project', self.target, '--mode', 'hooks'], expected=1)
        agy_path.write_text(json.dumps(agy_orig), encoding='utf-8')

        # .claude/settings.json and .codex/hooks.json must reject ../axiarch-scripts/...
        for rel, hook_key in (('.claude/settings.json', 'PreToolUse'), ('.codex/hooks.json', 'PreToolUse')):
            with self.subTest(config=rel):
                cfg_path = self.target / rel
                orig = json.loads(cfg_path.read_text(encoding='utf-8'))
                bad = copy.deepcopy(orig)
                bad['hooks'][hook_key][0]['hooks'][0]['command'] = 'bash ../axiarch-scripts/axiarch-protect-antifull.sh'
                cfg_path.write_text(json.dumps(bad), encoding='utf-8')
                self.run_cmd(['python3', self.target / 'axiarch-scripts/axiarch_inspect.py',
                              '--project', self.target, '--mode', 'hooks'], expected=1)
                cfg_path.write_text(json.dumps(orig), encoding='utf-8')

    def test_diff_guard_env_hygiene_invalid_inputs_and_unwritable_tmpdir(self):
        self.fixture()
        self.git('init', '-q')
        self.git('add', '.')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                 '-c', 'commit.gpgsign=false', 'commit', '-qm', 'init')
        (self.target / 'big.txt').write_text('line\n' * 10, encoding='utf-8')
        cid = 'conv-hygiene'

        # 1. Poisoned internal env vars are unset by axiarch-diff-guard.sh
        poisoned = {
            'AXIARCH_DIFF_CLEAR_NOTICE': '1',
            'AXIARCH_DIFF_INPUT_ERROR': '1',
            'AXIARCH_DIFF_HOOK_EVENT': 'PostInvocation',
            'AXIARCH_DIFF_GUARD_MODE': 'warn',
            'AXIARCH_DIFF_GUARD_MAX_LINES': '5',
            'AXIARCH_DIFF_GUARD_MAX_FILES': '20',
        }
        pt = self.run_agy_hook('PostToolUse', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostToolUse',
            'toolCall': {'id': 'c1', 'name': 'edit_file', 'args': {}},
        }, extra=poisoned)
        self.assertEqual(json.loads(pt.stdout), {})
        pi = self.run_agy_hook('PostInvocation', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostInvocation',
        }, extra=poisoned)
        self.assertIn('Changed lines=10/5', json.loads(pi.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

        # 2. off mode and ALLOW=1 return {} cleanly in Antigravity
        for bypass_env in ({'AXIARCH_DIFF_GUARD_MODE': 'off'}, {'AXIARCH_DIFF_GUARD_ALLOW': '1'}):
            with self.subTest(bypass=bypass_env):
                res = self.run_agy_hook('PostInvocation', {
                    'conversationId': cid, 'cwd': str(self.target), 'hookEventName': 'PostInvocation',
                }, extra=bypass_env)
                self.assertEqual(json.loads(res.stdout), {})

        # 3. Invalid conversationId / stepIdx / initialNumSteps / invocationNum are surfaced
        bad_inv = self.run_agy_hook('PostInvocation', {
            'conversationId': '../evil', 'cwd': str(self.target), 'hookEventName': 'PostInvocation',
        })
        self.assertIn('DIFF GUARD UNASSESSED', json.loads(bad_inv.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        bad_steps = self.run_agy_hook('PostInvocation', {
            'conversationId': cid, 'cwd': str(self.target), 'hookEventName': 'PostInvocation', 'initialNumSteps': -1,
        })
        self.assertIn('DIFF GUARD UNASSESSED', json.loads(bad_steps.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        bad_pre = self.run_agy_hook('PreInvocation', {
            'conversationId': cid, 'cwd': str(self.target), 'hookEventName': 'PreInvocation', 'invocationNum': 'bad',
        })
        self.assertIn('[HOOK INPUT WARNING]', json.loads(bad_pre.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

        # 4. Unavailable/unwritable TMPDIR produces DIFF GUARD UNASSESSED on PostInvocation rather than silent {}
        # Missing directory and regular file fail deterministically even under root or WSL drvfs.
        not_a_dir = self.root / 'tmpdir-is-a-file'
        not_a_dir.write_text('not a dir\n', encoding='utf-8')
        for bad_tmp in (self.root / 'missing-tmpdir', not_a_dir):
            with self.subTest(bad_tmp=bad_tmp.name):
                res_bad = self.run_agy_hook('PostInvocation', {
                    'conversationId': cid, 'cwd': str(self.target), 'hookEventName': 'PostInvocation',
                }, extra={'TMPDIR': str(bad_tmp)})
                self.assertIn('DIFF GUARD UNASSESSED', json.loads(res_bad.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        if hasattr(os, 'geteuid') and os.geteuid() != 0:
            ro_tmp = self.root / 'readonly-tmp'
            ro_tmp.mkdir(mode=0o500)
            self.addCleanup(lambda: ro_tmp.chmod(0o700))
            if not os.access(ro_tmp, os.W_OK):
                ro_res = self.run_agy_hook('PostInvocation', {
                    'conversationId': cid, 'cwd': str(self.target), 'hookEventName': 'PostInvocation',
                }, extra={'TMPDIR': str(ro_tmp)})
                self.assertIn('DIFF GUARD UNASSESSED', json.loads(ro_res.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

        # 4b. Invalid conversationId or malformed JSON in PostToolUse must not clobber an existing legacy diff notice
        legacy_key = hashlib.sha1(f'{os.getuid()}:{self.target.resolve()}:legacy'.encode('utf-8')).hexdigest()[:12]
        legacy_notice = self.cache / f'axiarch-diff-notice-{legacy_key}.json'
        legacy_payload = json.dumps({'mode': 'warn', 'reason': 'preserved-legacy-notice'})
        legacy_notice.write_text(legacy_payload, encoding='utf-8')
        self.run_agy_hook('PostToolUse', {
            'conversationId': '../evil', 'cwd': str(self.target), 'hookEventName': 'PostToolUse',
            'toolCall': {'id': 'c-bad-sess', 'name': 'edit_file', 'args': {}},
        })
        self.assertEqual(legacy_notice.read_text(encoding='utf-8'), legacy_payload)
        hooks_cfg_pt = json.loads((self.target / '.agents/hooks.json').read_text(encoding='utf-8'))['axiarch']
        broken_pt = self.run_cmd(
            ['/bin/sh', '-c', hooks_cfg_pt['PostToolUse'][0]['hooks'][0]['command']],
            text='{broken-json', cwd=self.target / '.agents',
            env=dict(self.env, TMPDIR=str(self.cache), AXIARCH_DIFF_GUARD_MODE='block'), expected=0,
        )
        self.assertEqual(json.loads(broken_pt.stdout), {})
        self.assertEqual(legacy_notice.read_text(encoding='utf-8'), legacy_payload)
        legacy_notice.unlink()

        # 4c. PostToolUse cache write OSError must not leak the private TMPDIR path in stderr
        secret_tmp = self.root / 'private-cache-secret-xyz'
        pt_cache_err = self.run_agy_hook('PostToolUse', {
            'conversationId': cid, 'cwd': str(self.target), 'hookEventName': 'PostToolUse',
            'toolCall': {'id': 'c-cache-err', 'name': 'edit_file', 'args': {}},
        }, extra={'TMPDIR': str(secret_tmp), 'AXIARCH_DIFF_GUARD_MAX_LINES': '5'})
        self.assertEqual(json.loads(pt_cache_err.stdout), {})
        self.assertNotIn('private-cache-secret-xyz', pt_cache_err.stderr)

        # 4d. Mismatched hookEventName in payload never overrides launcher AXIARCH_HOOK_EVENT contract
        pt_mismatch = self.run_agy_hook('PostToolUse', {
            'conversationId': cid, 'cwd': str(self.target), 'hookEventName': 'PostInvocation',
            'toolCall': {'id': 'c-ev-mis', 'name': 'edit_file', 'args': {}},
        })
        self.assertEqual(json.loads(pt_mismatch.stdout), {})
        pi_mismatch = self.run_agy_hook('PostInvocation', {
            'conversationId': cid, 'cwd': str(self.target), 'hookEventName': 'PostToolUse',
        })
        self.assertIn('DIFF GUARD UNASSESSED', json.loads(pi_mismatch.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])

        # 4e. PostInvocation launcher fallback honors AXIARCH_DIFF_GUARD_MODE=block with terminate
        hooks_cfg = json.loads((self.target / '.agents/hooks.json').read_text(encoding='utf-8'))['axiarch']
        diff_script = self.target / 'axiarch-scripts/axiarch-diff-guard.sh'
        diff_script_backup = diff_script.read_bytes()
        diff_script.unlink()
        try:
            pi_block_fb = self.run_cmd(
                ['/bin/sh', '-c', hooks_cfg['PostInvocation'][0]['command']],
                text='{}', cwd=self.target / '.agents',
                env=dict(self.env, AXIARCH_DIFF_GUARD_MODE='block'), expected=0,
            )
            fb_out = json.loads(pi_block_fb.stdout)
            self.assertEqual(fb_out.get('terminationBehavior'), 'terminate')
            self.assertIn('DIFF GUARD UNASSESSED', fb_out['injectSteps'][0]['systemMessage']['systemMessage'])
        finally:
            diff_script.write_bytes(diff_script_backup)

        # 5. Missing axiarch_diff.py + PostToolUse payload containing '"hookEventName":"PostInvocation"' in args stays {}
        (self.target / 'axiarch-scripts/axiarch_diff.py').unlink()
        tricky_pt = self.run_agy_hook('PostToolUse', {
            'conversationId': cid,
            'cwd': str(self.target),
            'hookEventName': 'PostToolUse',
            'toolCall': {'id': 'c2', 'name': 'edit_file', 'args': {'Replacement': '{"hookEventName":"PostInvocation"}'}},
        })
        self.assertEqual(json.loads(tricky_pt.stdout), {})

    def test_ref_traversal_rejection_skills_edge_cases_and_runtime_env_precedence(self):
        self.install_source()
        self.target = self.source

        # 1. Ref / version path traversal rejected before any network call
        standalone_init = self.root / 'standalone-init.sh'
        shutil.copy2(self.source / 'init.sh', standalone_init)
        for bad_ref in ('tags/../../evil', 'heads/main//x', 'heads/main/', 'refs/heads/main', 'tags/v1..2', 'tags/.', 'heads/./main', 'tags/-bad'):
            with self.subTest(init_ref=bad_ref):
                dest = self.root / 'never-created'
                env = dict(self.env, AXIARCH_REF=bad_ref)
                res = self.run_cmd(
                    ['bash', standalone_init, dest],
                    text='1\n1\n3\nn\nn\n', env=env, expected=2,
                )
                self.assertIn('Invalid AXIARCH_REF', res.stdout + res.stderr)
                self.assertFalse(dest.exists())
        for upgrade_args in (
            ['--to', '../evil', '--dry-run'],
            ['--to', '.', '--dry-run'],
            ['--to', '-bad', '--dry-run'],
            ['--ref', 'heads/a..b', '--dry-run'],
            ['--ref', 'heads/./main', '--dry-run'],
            ['--from-ref', 'tags/v1//x', '--dry-run'],
        ):
            with self.subTest(upgrade_args=upgrade_args):
                res = self.run_cmd(
                    ['bash', self.source / 'axiarch-scripts/axiarch-upgrade.sh', '--target', self.target, *upgrade_args],
                    expected=2,
                )
                self.assertIn('Invalid', res.stdout + res.stderr)

        # 2. --agent all happy path + --clean, invalid --agent, corrupted UTF-8 skill protection, non-empty dir retained
        script = self.target / 'axiarch-scripts/axiarch-prompts-install.sh'
        bad_agent = self.run_cmd(['bash', script, '--target', self.target, '--agent', 'bad-agent'], expected=3)
        self.assertIn('prompts --agent must be', bad_agent.stdout + bad_agent.stderr)
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'all', '--lang', 'ja'])
        self.assertTrue(list((self.target / '.claude/commands').glob('axiarch-*.md')))
        skills = sorted((self.target / '.agents/skills').glob('axiarch-*/SKILL.md'))
        self.assertTrue(skills)
        # Non-empty skill folder retains extra file on --clean
        extra_note = skills[0].parent / 'extra-note.txt'
        extra_note.write_text('keep me\n', encoding='utf-8')
        # Corrupted UTF-8 skill blocks overwrite with exit 3
        bad_utf8 = skills[1]
        orig_bytes = bad_utf8.read_bytes()
        bad_utf8.write_bytes(b'\xff\xfe\xfd')
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'antigravity', '--lang', 'en'], expected=3)
        self.assertEqual(bad_utf8.read_bytes(), b'\xff\xfe\xfd')
        bad_utf8.write_bytes(orig_bytes)
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'all', '--clean'])
        self.assertEqual(list((self.target / '.claude/commands').glob('axiarch-*.md')), [])
        self.assertEqual(list((self.target / '.agents/skills').glob('axiarch-*/SKILL.md')), [])
        self.assertTrue(extra_note.is_file())

        # 3. axiarch-init-task-md.sh preserves first INPUT_WARNING when both workspacePaths and conversationId are invalid
        self.cache = self.root / 'agy-ref-cache'
        self.cache.mkdir()
        bad_both = self.run_agy_hook('SessionStart', {
            'conversationId': '../bad',
            'workspacePaths': [str(self.root / 'missing-dir')],
            'hookEventName': 'SessionStart',
        })
        msg = json.loads(bad_both.stdout)['injectSteps'][0]['systemMessage']['systemMessage']
        self.assertIn('Hook working project unresolved', msg)

        # 3b. Case-colliding lowercase skill.md blocks generation with exit 3 on case-sensitive/insensitive filesystems
        case_slug = next(s.parent.name for s in skills if s.parent.name != skills[0].parent.name)
        case_dir = self.target / '.agents/skills' / case_slug
        case_dir.mkdir(parents=True, exist_ok=True)
        (case_dir / 'skill.md').write_text('custom lowercase\n', encoding='utf-8')
        self.run_cmd(['bash', script, '--target', self.target, '--agent', 'antigravity', '--lang', 'ja'], expected=3)
        self.assertEqual((case_dir / 'skill.md').read_text(encoding='utf-8'), 'custom lowercase\n')
        (case_dir / 'skill.md').unlink()
        case_dir.rmdir()

        # 4. ANTIGRAVITY_AGENT=1 prioritizes ANTIGRAVITY_CONVERSATION_ID over CODEX_THREAD_ID in axiarch_state.py
        coexist_env = dict(self.env, ANTIGRAVITY_AGENT='1', ANTIGRAVITY_CONVERSATION_ID='agy-wins', CODEX_THREAD_ID='codex-loses')
        self.run_cmd(
            ['bash', self.target / 'axiarch-scripts/axiarch-task-state.sh',
             '--project', self.target, '--mode', 'session-start', '--task', 't-coexist'],
            env=coexist_env,
        )
        resolved = self.run_cmd(
            ['bash', self.target / 'axiarch-scripts/axiarch-task-state.sh',
             '--project', self.target, '--mode', 'path'],
            env=coexist_env,
        )
        self.assertTrue(resolved.stdout.strip().endswith('/.axiarch/sessions/agy-wins'))

    def test_cross_platform_sh_launcher_symlink_boundaries_and_mixed_payloads(self):
        self.fixture()
        self.git('init', '-q')
        self.git('add', '.')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                 '-c', 'commit.gpgsign=false', 'commit', '-qm', 'init')
        hooks_cfg = json.loads((self.target / '.agents/hooks.json').read_text(encoding='utf-8'))['axiarch']
        hook_cwd = self.target / '.agents'
        sh_env = dict(self.env, TMPDIR=str(self.cache), AXIARCH_REMINDER_TTL_SECONDS='0')

        # 1. POSIX /bin/sh (dash on Ubuntu/WSL2, sh on macOS) executes all 5 bundled hook commands cleanly
        sh_start = self.run_cmd(
            ['/bin/sh', '-c', hooks_cfg['SessionStart'][0]['command']],
            text=json.dumps({'conversationId': 'sh-conv-1', 'workspacePaths': [str(self.target)], 'hookEventName': 'SessionStart'}),
            cwd=hook_cwd, env=sh_env, expected=0,
        )
        self.assertIn('[AXIARCH TASK STATE]', json.loads(sh_start.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        sh_pre = self.run_cmd(
            ['/bin/sh', '-c', hooks_cfg['PreInvocation'][0]['command']],
            text=json.dumps({'conversationId': 'sh-conv-1', 'cwd': str(self.target), 'invocationNum': 0, 'lastUserInput': 'hi', 'hookEventName': 'PreInvocation'}),
            cwd=hook_cwd, env=sh_env, expected=0,
        )
        self.assertIn('[AXIARCH BOOT]', json.loads(sh_pre.stdout)['injectSteps'][0]['systemMessage']['systemMessage'])
        sh_tool = self.run_cmd(
            ['/bin/sh', '-c', hooks_cfg['PreToolUse'][0]['hooks'][0]['command']],
            text=json.dumps({'conversationId': 'sh-conv-1', 'cwd': str(self.target), 'hookEventName': 'PreToolUse',
                             'toolCall': {'id': 'c1', 'name': 'write_file', 'args': {'Path': 'AXIARCH.md', 'Overwrite': True}}}),
            cwd=hook_cwd, env=sh_env, expected=0,
        )
        self.assertEqual(json.loads(sh_tool.stdout)['decision'], 'deny')

        # 2. Mixed or non-Antigravity payload under Antigravity PreToolUse stays fail-closed (exit 0 + deny)
        for bad_payload in (
            {'tool_name': 'other', 'toolCall': {'id': 'c2', 'name': 'write_file', 'args': {'Path': 'AXIARCH.md', 'Overwrite': True}}},
            {'tool_name': 'other'},
        ):
            with self.subTest(mixed_payload=bad_payload):
                res = self.run_cmd(
                    ['/bin/sh', '-c', hooks_cfg['PreToolUse'][0]['hooks'][0]['command']],
                    text=json.dumps(bad_payload), cwd=hook_cwd, env=sh_env, expected=0,
                )
                self.assertEqual(json.loads(res.stdout)['decision'], 'deny')

        # 3. Symlinked artifactDirectoryPath allows regular files inside it, while '/' or project_real as artifactDirectoryPath is ignored
        real_art = self.root / 'real-artifacts'
        real_art.mkdir()
        (real_art / 'plan.md').write_text('draft\n', encoding='utf-8')
        art_link = self.root / 'artifacts-symlink'
        art_link.symlink_to(real_art)
        ok_art = self.run_agy_hook('PreToolUse', {
            'conversationId': 'sh-conv-1', 'cwd': str(self.target), 'artifactDirectoryPath': str(art_link),
            'hookEventName': 'PreToolUse',
            'toolCall': {'id': 'c3', 'name': 'write_file', 'args': {'Path': str(art_link / 'plan.md'), 'Overwrite': True}},
        })
        self.assertEqual(json.loads(ok_art.stdout), {'decision': 'allow'})
        for dangerous_art in ('/', str(self.target), str(self.target.parent)):
            with self.subTest(dangerous_artifact_dir=dangerous_art):
                blocked_art = self.run_agy_hook('PreToolUse', {
                    'conversationId': 'sh-conv-1', 'cwd': str(self.target), 'artifactDirectoryPath': dangerous_art,
                    'hookEventName': 'PreToolUse',
                    'toolCall': {'id': 'c4', 'name': 'write_file', 'args': {'Path': 'AXIARCH.md', 'Overwrite': True}},
                })
                self.assertEqual(json.loads(blocked_art.stdout)['decision'], 'deny')

        # 4. Out-of-project 2-level ancestor symlink blocks Append: true
        outside_real = self.root / 'outside-real'
        (outside_real / 'sub').mkdir(parents=True)
        (outside_real / 'sub/existing.log').write_text('keep\n', encoding='utf-8')
        outside_link = self.root / 'outside-sym'
        outside_link.symlink_to(outside_real)
        deep_append = self.run_agy_hook('PreToolUse', {
            'conversationId': 'sh-conv-1', 'cwd': str(self.target), 'hookEventName': 'PreToolUse',
            'toolCall': {'id': 'c5', 'name': 'write_file', 'args': {'Path': str(outside_link / 'sub/existing.log'), 'Append': True}},
        })
        self.assertEqual(json.loads(deep_append.stdout)['decision'], 'deny')

        # 5. Absolute allowlist must NOT expand user symlinks (a swapped dir link must never authorize external files),
        #    while physical absolute paths (and macOS /var -> /private/var system prefix) remain authorized.
        outside_target = self.root / 'outside-secret.txt'
        outside_target.write_text('secret\n', encoding='utf-8')
        swapped_dir = self.target / 'generated-abs'
        swapped_dir.symlink_to(self.root)
        (self.target / '.agents/axiarch-overwrite-allow.txt').write_text(f'{swapped_dir}/*\n', encoding='utf-8')
        deny_swapped = self.run_agy_hook('PreToolUse', {
            'conversationId': 'sh-conv-1', 'cwd': str(self.target), 'hookEventName': 'PreToolUse',
            'toolCall': {'id': 'c6a', 'name': 'write_file', 'args': {'Path': str(swapped_dir / 'outside-secret.txt'), 'Overwrite': True}},
        })
        self.assertEqual(json.loads(deny_swapped.stdout)['decision'], 'deny')

        gen_file = self.target / 'gen.txt'
        gen_file.write_text('generated\n', encoding='utf-8')
        abs_pattern = f'{self.target.resolve()}/gen*.txt'
        if sys.platform == 'darwin' and abs_pattern.startswith('/private/var/'):
            abs_pattern = abs_pattern[len('/private'):]
        (self.target / '.agents/axiarch-overwrite-allow.txt').write_text(abs_pattern + '\n', encoding='utf-8')
        allow_abs = self.run_agy_hook('PreToolUse', {
            'conversationId': 'sh-conv-1', 'cwd': str(self.target), 'hookEventName': 'PreToolUse',
            'toolCall': {'id': 'c6b', 'name': 'write_file', 'args': {'Path': str(gen_file), 'Overwrite': True}},
        })
        self.assertEqual(json.loads(allow_abs.stdout), {'decision': 'allow'})

        # 6. inside() accepts unresolved root whose own ancestor is a symlink (macOS /tmp, /var safety) and rejects '.'
        proj_alias = self.root / 'proj-alias'
        proj_alias.symlink_to(self.target)
        from axiarch_state import inside as state_inside
        self.assertEqual(state_inside(proj_alias, 'AXIARCH.md'), proj_alias / 'AXIARCH.md')
        with self.assertRaises(ValueError):
            state_inside(proj_alias, '.')

        # 7. Symlinked axiarch-scripts directory is rejected by launcher with accurate 'script unavailable' stdout JSON
        #    and axiarch_inspect.py reports exit 1 JSON without crashing with exit 2
        real_scripts = self.root / 'moved-scripts'
        shutil.move(str(self.target / 'axiarch-scripts'), str(real_scripts))
        (self.target / 'axiarch-scripts').symlink_to(real_scripts)
        sym_dir_res = self.run_cmd(
            ['/bin/sh', '-c', hooks_cfg['PreToolUse'][0]['hooks'][0]['command']],
            text='{}', cwd=hook_cwd, env=sh_env, expected=0,
        )
        sym_dir_out = json.loads(sym_dir_res.stdout)
        self.assertEqual(sym_dir_out['decision'], 'deny')
        self.assertIn('script unavailable', sym_dir_out['reason'])
        inspect_res = self.run_cmd(
            ['python3', real_scripts / 'axiarch_inspect.py', '--project', self.target, '--mode', 'hooks', '--json'],
            expected=1,
        )
        inspected = json.loads(inspect_res.stdout)
        self.assertTrue(any(r['issues'] for r in inspected))

        # 8. Conflicting event-name / prompt fields are rejected and OSError paths are not leaked in stderr
        ev_conflict = self.run_cmd(
            ['python3', real_scripts / 'axiarch_hook.py', 'event-name'],
            text=json.dumps({'hookEventName': 'PostInvocation', 'hook_event_name': 'PostToolUse'}),
            expected=2,
        )
        self.assertIn('conflicting', ev_conflict.stderr)
        pr_conflict = self.run_cmd(
            ['python3', real_scripts / 'axiarch_hook.py', 'prompt'],
            text=json.dumps({'prompt': 'a', 'lastUserInput': 'b'}),
            expected=2,
        )
        self.assertIn('conflicting', pr_conflict.stderr)
        missing_secret_path = self.root / 'private-secret-folder-xyz'
        scope_missing = self.run_cmd(
            ['python3', real_scripts / 'axiarch_scope.py', '--project', str(missing_secret_path)],
            text='{}', expected=2,
        )
        self.assertNotIn('private-secret-folder-xyz', scope_missing.stderr)
        inspect_missing = self.run_cmd(
            ['python3', real_scripts / 'axiarch_inspect.py', '--project', str(missing_secret_path), '--mode', 'lessons'],
            expected=2,
        )
        self.assertNotIn('private-secret-folder-xyz', inspect_missing.stderr)


if __name__ == '__main__':
    unittest.main()
