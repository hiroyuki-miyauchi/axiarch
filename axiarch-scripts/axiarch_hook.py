#!/usr/bin/env python3
"""Strict hook input, JSON context output and disposable reminder cache."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import time

sys.dont_write_bytecode = True
from axiarch_state import identifier, inside, strict_json


def codex_command(script):
    """Portable launcher: nearest canonical project, including non-Git folders.

    This fixed command is also recognized by the read-only wiring inspector.
    Never evaluate arbitrary configuration while diagnosing it.
    """
    if script not in ('axiarch-init-task-md.sh', 'axiarch-boot-reminder.sh',
                      'axiarch-protect-antifull.sh', 'axiarch-diff-guard.sh'):
        raise ValueError('unsupported hook script')
    return ('axiarch_root="$PWD"; while [ ! -f "$axiarch_root/AXIARCH.md" ]; do '
            '[ "$axiarch_root" != / ] || { printf "%s\\n" '
            '"Axiarch hook: project root unresolved / 正本の場所を特定できません" >&2; exit 2; }; '
            'axiarch_root=${axiarch_root%/*}; '
            '[ -n "$axiarch_root" ] || axiarch_root=/; done; '
            'CLAUDE_PROJECT_DIR="$axiarch_root" AXIARCH_HOOK_AGENT=codex '
            'bash "$axiarch_root/axiarch-scripts/' + script + '"')


def antigravity_command(script, event=None):
    """Portable Antigravity launcher: nearest canonical project, protojson-safe fallback.

    Antigravity runs hook commands with CWD set to the directory containing
    hooks.json (e.g. .agents/) and fails open on non-zero exit codes. Emit a
    valid protojson payload with exit 0 when AXIARCH.md or the script cannot be
    resolved so PreToolUse stays fail-closed and lifecycle hooks emit an
    explicit warning.
    """
    def _fallback_pair(root_msg, script_msg):
        return (
            '{"injectSteps":[{"systemMessage":{"systemMessage":"' + root_msg + '"}}]}',
            '{"injectSteps":[{"systemMessage":{"systemMessage":"' + script_msg + '"}}]}',
        )

    fallbacks = {
        'axiarch-init-task-md.sh': _fallback_pair(
            '[TASK STATE WARNING] Axiarch hook: project root unresolved / 正本の場所を特定できません',
            '[TASK STATE WARNING] Axiarch hook: script unavailable / フックスクリプトを実行できません',
        ),
        'axiarch-boot-reminder.sh': _fallback_pair(
            '[HOOK INPUT WARNING] Axiarch hook: project root unresolved / 正本の場所を特定できません',
            '[HOOK INPUT WARNING] Axiarch hook: script unavailable / フックスクリプトを実行できません',
        ),
        'axiarch-protect-antifull.sh': (
            '{"decision":"deny","reason":"Axiarch hook: project root unresolved / 正本の場所を特定できません"}',
            '{"decision":"deny","reason":"Axiarch hook: script unavailable / フックスクリプトを実行できません"}',
        ),
        'axiarch-diff-guard.sh': (
            _fallback_pair(
                '[DIFF GUARD UNASSESSED] Axiarch hook: project root unresolved / 正本の場所を特定できません',
                '[DIFF GUARD UNASSESSED] Axiarch hook: script unavailable / フックスクリプトを実行できません',
            )
            if event == 'PostInvocation' else ('{}', '{}')
        ),
    }
    if script not in fallbacks:
        raise ValueError('unsupported hook script')
    root_fb, script_fb = fallbacks[script]
    if script == 'axiarch-diff-guard.sh' and event == 'PostInvocation':
        def _post_inv_emit(msg):
            warn_json = '{"injectSteps":[{"systemMessage":{"systemMessage":"' + msg + '"}}]}'
            block_json = ('{"injectSteps":[{"systemMessage":{"systemMessage":"' + msg + '"}},'
                          '{"errorMessage":{"userMessage":"' + msg + '"}}],'
                          '"terminationBehavior":"terminate"}')
            return ('case "${AXIARCH_DIFF_GUARD_MODE:-warn}" in '
                    'block) printf \'%s\\n\' \'' + block_json + '\' ;; '
                    '*) printf \'%s\\n\' \'' + warn_json + '\' ;; esac')
        root_emit = _post_inv_emit('[DIFF GUARD UNASSESSED] Axiarch hook: project root unresolved / 正本の場所を特定できません')
        script_emit = _post_inv_emit('[DIFF GUARD UNASSESSED] Axiarch hook: script unavailable / フックスクリプトを実行できません')
    else:
        root_emit = 'printf \'%s\\n\' \'' + root_fb + '\''
        script_emit = 'printf \'%s\\n\' \'' + script_fb + '\''
    event_env = f' AXIARCH_HOOK_EVENT={event}' if event in ('PostToolUse', 'PostInvocation') else ''
    return ('axiarch_root="$PWD"; '
            'case "$axiarch_root" in /*) ;; *) '
            + root_emit + '; '
            'printf \'%s\\n\' \'Axiarch hook: project root unresolved / 正本の場所を特定できません\' >&2; exit 0 ;; esac; '
            'while [ ! -f "$axiarch_root/AXIARCH.md" ] || [ -L "$axiarch_root/AXIARCH.md" ]; do '
            '[ "$axiarch_root" != / ] || { ' + root_emit + '; '
            'printf \'%s\\n\' \'Axiarch hook: project root unresolved / 正本の場所を特定できません\' >&2; exit 0; }; '
            'axiarch_root=${axiarch_root%/*}; '
            '[ -n "$axiarch_root" ] || axiarch_root=/; done; '
            'command -v bash >/dev/null 2>&1 && '
            '[ -d "$axiarch_root/axiarch-scripts" ] && [ ! -L "$axiarch_root/axiarch-scripts" ] && '
            '[ -f "$axiarch_root/axiarch-scripts/' + script + '" ] && '
            '[ ! -L "$axiarch_root/axiarch-scripts/' + script + '" ] && '
            '[ -r "$axiarch_root/axiarch-scripts/' + script + '" ] || '
            '{ ' + script_emit + '; '
            'printf \'%s\\n\' \'Axiarch hook: script unavailable / フックスクリプトを実行できません\' >&2; exit 0; }; '
            'CLAUDE_PROJECT_DIR="$axiarch_root" AXIARCH_HOOK_AGENT=antigravity' + event_env + ' '
            'bash "$axiarch_root/axiarch-scripts/' + script + '"')


def is_antigravity_payload(data):
    """Identify Antigravity protojson events without hijacking Claude/Codex payloads."""
    has_claude = any(key in data for key in ('tool_name', 'hook_event_name', 'tool_input', 'session_id'))
    has_agy = any(key in data for key in ('conversationId', 'toolCall', 'lastUserInput',
                                          'invocationNum', 'workspacePaths', 'artifactDirectoryPath',
                                          'hookEventName'))
    if has_claude and has_agy:
        raise ValueError('conflicting hook payload schemas')
    if has_claude and os.environ.get('AXIARCH_HOOK_AGENT') == 'antigravity':
        raise ValueError('unexpected non-Antigravity payload under Antigravity hook')
    if has_claude:
        return False
    if has_agy:
        return True
    return os.environ.get('AXIARCH_HOOK_AGENT') == 'antigravity'


def _find_project_above(directory):
    resolved = Path(directory).resolve()
    for candidate in (resolved, *resolved.parents):
        marker = candidate / 'AXIARCH.md'
        if not marker.is_symlink() and marker.is_file():
            return str(candidate)
    return None


def _resolve_workspace_entry(paths, project):
    """Resolve (working_dir, project_root) from Antigravity workspacePaths."""
    if not isinstance(paths, list) or not paths:
        raise ValueError('hook workspacePaths must be a nonempty list')
    validated = []
    for item in paths:
        if not isinstance(item, str) or not item or '\x00' in item or not os.path.isabs(item):
            raise ValueError('hook workspacePaths entries must be absolute directories')
        if not os.path.isdir(item):
            raise ValueError('hook workspacePaths entry is unavailable')
        validated.append(item)
    if isinstance(project, str) and project and '\x00' not in project and os.path.isdir(project):
        project_real = os.path.realpath(project)
        marker = os.path.join(project_real, 'AXIARCH.md')
        if not os.path.islink(marker) and os.path.isfile(marker):
            resolved_items = [(item, os.path.realpath(item)) for item in validated]
            for item, item_real in resolved_items:
                if item_real == project_real:
                    return item, project_real
            for item, item_real in resolved_items:
                if _is_within_directory(item_real, project_real) and _find_project_above(item) == project_real:
                    return item, project_real
            for item, item_real in resolved_items:
                if _is_within_directory(project_real, item_real):
                    return item, project_real
    matches = []
    seen = set()
    for item in validated:
        found = _find_project_above(item)
        if found and found not in seen:
            seen.add(found)
            matches.append((item, found))
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise ValueError('ambiguous AXIARCH.md across hook workspacePaths; original checkout was not substituted')
    raise ValueError('no AXIARCH.md above hook workspacePaths; original checkout was not substituted')


def working_directory(data, project):
    if 'cwd' in data:
        value = data['cwd']
    elif 'workspacePaths' in data:
        value, _ = _resolve_workspace_entry(data['workspacePaths'], project)
        return value
    else:
        value = project
    if not isinstance(value, str) or not value or '\x00' in value or not os.path.isabs(value):
        raise ValueError('hook cwd must be an absolute directory')
    if not os.path.isdir(value):
        raise ValueError('hook cwd is unavailable')
    return value


def active_project(data, project):
    if 'cwd' not in data and 'workspacePaths' not in data:
        return project  # Backward-compatible direct invocation without a payload.
    if 'cwd' not in data and 'workspacePaths' in data:
        _, resolved = _resolve_workspace_entry(data['workspacePaths'], project)
        return resolved
    found = _find_project_above(working_directory(data, project))
    if found:
        return found
    raise ValueError('no AXIARCH.md above hook cwd; original checkout was not substituted')


def patch_destinations(data, project):
    """Inspect the native apply_patch envelope; never run or modify the patch.

    Add and move destinations are checked against the original filesystem,
    including delete/add pairs. Update hunks remain the agent's diff review.
    Unknown patch syntax fails closed rather than guessing a destination.
    """
    cwd = working_directory(data, project)
    value = data.get('tool_input')
    patch = value.get('command') if isinstance(value, dict) else None
    if not isinstance(patch, str) or '\x00' in patch:
        raise ValueError('apply_patch requires tool_input.command patch text')
    # Native Rust str::lines splits LF/CRLF only. Python splitlines also splits
    # NEL, vertical tab and Unicode separators that may be part of a filename;
    # treating them as patch boundaries could miss an existing destination.
    lines = [line[:-1] if line.endswith('\r') else line
             for line in patch.strip().split('\n')]
    if len(lines) < 3 or lines[0] != '*** Begin Patch' or lines[-1] != '*** End Patch':
        raise ValueError('unsupported apply_patch envelope')
    kind = None
    destinations = []
    can_move = False
    for line in lines[1:-1]:
        operation = next((op for op in ('Add File', 'Update File', 'Delete File', 'Move to')
                          if line.startswith('*** ' + op + ': ')), None)
        if operation:
            name = line[len('*** ' + operation + ': '):]
            if not name:
                raise ValueError('empty patch path')
            if name != name.strip():
                raise ValueError('ambiguous whitespace in patch path; use the exact unpadded path')
            if operation == 'Move to':
                if kind != 'Update File' or not can_move:
                    raise ValueError('misplaced patch move')
                can_move = False
            else:
                kind = operation
                can_move = kind == 'Update File'
            if operation in ('Add File', 'Move to'):
                destinations.append(os.path.join(cwd, name))
        elif kind == 'Add File' and line.startswith('+'):
            pass
        elif kind == 'Update File' and (line.startswith((' ', '+', '-', '@@'))
                                       or line == '*** End of File' or not line):
            can_move = False
        else:
            raise ValueError('unsupported apply_patch body')
    return destinations


def write_agent(data, project):
    """Route Write exceptions without borrowing another native agent's scope.

    The old standalone Write interface predates native apply_patch support.
    Retain its Codex fallback only without native metadata or Claude context.
    Environment hints are not authorization to replace installed permissions.
    """
    if data.get('tool_name') != 'Write':
        raise ValueError('Write event required for allowlist selection')
    if 'hook_event_name' in data:
        if data['hook_event_name'] != 'PreToolUse':
            raise ValueError('invalid Write hook event; exception not granted')
        return 'claude'
    root = Path(project)
    if os.environ.get('AXIARCH_HOOK_AGENT') == 'claude' or any(
            os.path.lexists(root / name) for name in
            ('.claude/settings.json', '.claude/axiarch-overwrite-allow.txt')):
        return 'claude'
    if os.environ.get('AXIARCH_HOOK_AGENT') == 'codex' or os.path.lexists(
            root / '.codex/axiarch-overwrite-allow.txt'):
        return 'codex'
    return 'claude'


def read_allowlist(project, agent):
    """Read a reviewed local exception file in full before granting permission.

    No linked configuration, shared inode, special file or partial decoding.
    This is a pre-operation check, not protection against concurrent writers.
    """
    folders = {'claude': '.claude', 'codex': '.codex', 'antigravity': '.agents'}
    if agent not in folders:
        raise ValueError('allowlist agent required')
    try:
        allow = inside(Path(project).resolve(), f'{folders[agent]}/axiarch-overwrite-allow.txt')
        if not allow.exists():
            return []
        fd = os.open(allow, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
                raise ValueError('private regular file required')
            value = stream.read().decode('utf-8')
        if '\x00' in value:
            raise ValueError('NUL in allowlist')
        # LF/CRLF only: Unicode separators may be literal filename characters.
        return [line.strip() for line in value.split('\n')
                if line.strip() and not line.lstrip().startswith('#')]
    except (OSError, ValueError) as error:
        # Do not echo permission-file contents or unrelated link destinations.
        raise ValueError(f'{agent} overwrite allowlist invalid or unreadable; exception not granted / '
                         '上書き許可リストを確認できません。例外は許可されません') from error


def _antigravity_deny(reason):
    print(json.dumps({'decision': 'deny', 'reason': reason}, ensure_ascii=True))
    print(f'[axiarch:protect-antifull] BLOCKED — {reason}', file=sys.stderr)
    return 0


def _antigravity_allow():
    print(json.dumps({'decision': 'allow'}, ensure_ascii=True))
    return 0


def _is_within_directory(target_real, directory_real):
    try:
        return os.path.commonpath([target_real, directory_real]) == directory_real
    except ValueError:
        return False


def _normalize_macos_system_prefix(path):
    """Normalize only root-owned macOS /tmp, /var, /etc prefixes; never expand user symlinks."""
    if sys.platform == 'darwin':
        for link, target in (('/tmp', '/private/tmp'), ('/var', '/private/var'), ('/etc', '/private/etc')):
            if (path == link or path.startswith(link + '/')) and _is_macos_system_root_symlink(link):
                return target + path[len(link):]
    return path


def _has_no_symlink_under(target_path, boundary_real, allowed_boundary_paths=()):
    """Return True iff target_path reaches an approved boundary path with no unapproved symlinks."""
    allowed = {os.path.normpath(p.rstrip('/') or '/') for p in allowed_boundary_paths if p}
    allowed.add(boundary_real)
    cur = target_path.rstrip('/') or '/'
    if os.path.islink(cur):
        return False
    while True:
        if os.path.realpath(cur) == boundary_real:
            cur_norm = os.path.normpath(cur)
            return cur_norm in allowed or _normalize_macos_system_prefix(cur_norm) in allowed
        if os.path.islink(cur):
            return False
        parent = os.path.dirname(cur)
        if parent == cur:
            return False
        cur = parent


def _collect_existing_reals(full_path):
    """Return deduplicated real paths for any existing target under POSIX or lexical semantics."""
    full_clean = full_path.rstrip('/') or '/'
    full_norm = os.path.normpath(full_clean)
    target_real = os.path.realpath(full_clean)
    existing_reals = []
    for candidate_path in (full_clean, target_real, full_norm):
        if os.path.lexists(candidate_path):
            real_candidate = os.path.realpath(candidate_path)
            if real_candidate not in existing_reals:
                existing_reals.append(real_candidate)
    return existing_reals


def _is_macos_system_root_symlink(path):
    """Allow only root-owned macOS /tmp, /var, /etc top-level system links."""
    if sys.platform != 'darwin' or path not in ('/tmp', '/var', '/etc'):
        return False
    try:
        return os.lstat(path).st_uid == 0
    except OSError:
        return False


def _has_no_user_symlinks_to_root(target_path):
    """Reject any symlink ancestor outside project/artifact scope except macOS root system links."""
    cur = target_path.rstrip('/') or '/'
    if os.path.islink(cur):
        return False
    while True:
        parent = os.path.dirname(cur)
        if parent == cur:
            return True
        if os.path.islink(parent) and not _is_macos_system_root_symlink(parent):
            return False
        cur = parent


def _safe_artifact_root(data, project_real):
    """Return (raw_dir, resolved_dir) only if artifactDirectoryPath is disjoint from the project root."""
    artifact_dir = data.get('artifactDirectoryPath')
    if not (isinstance(artifact_dir, str) and artifact_dir and '\x00' not in artifact_dir
            and os.path.isabs(artifact_dir) and os.path.isdir(artifact_dir)):
        return None, None
    artifact_real = os.path.realpath(artifact_dir)
    if (artifact_real == '/'
            or _is_within_directory(project_real, artifact_real)
            or _is_within_directory(artifact_real, project_real)):
        return None, None
    return artifact_dir, artifact_real


def _safe_append_target(full_clean, raw_path, base, resolved_project, project_real,
                        artifact_raw=None, artifact_real=None):
    """Verify append target has no '..' traversal or unapproved symlink redirection."""
    full_norm = os.path.normpath(full_clean)
    if '..' in Path(raw_path).parts or os.path.islink(full_clean) or os.path.islink(full_norm):
        return False
    base_real = os.path.realpath(base)
    if not os.path.isabs(raw_path):
        allowed_base = (base, base_real)
        return (_has_no_symlink_under(full_clean, base_real, allowed_base)
                and _has_no_symlink_under(full_norm, base_real, allowed_base))
    target_real = os.path.realpath(full_clean)
    norm_real = os.path.realpath(full_norm)
    if _is_within_directory(target_real, project_real) and _is_within_directory(norm_real, project_real):
        allowed_proj = (resolved_project, project_real, base, base_real)
        return (_has_no_symlink_under(full_clean, project_real, allowed_proj)
                and _has_no_symlink_under(full_norm, project_real, allowed_proj))
    if artifact_real and _is_within_directory(target_real, artifact_real) and _is_within_directory(norm_real, artifact_real):
        allowed_art = (artifact_raw, artifact_real)
        return (_has_no_symlink_under(full_clean, artifact_real, allowed_art)
                and _has_no_symlink_under(full_norm, artifact_real, allowed_art))
    return _has_no_user_symlinks_to_root(full_clean) and _has_no_user_symlinks_to_root(full_norm)


def _normalize_allow_pattern(pattern, project_real):
    """Normalize only macOS root system links (/tmp, /var, /etc); never expand user symlinks."""
    if not os.path.isabs(pattern):
        return os.path.join(project_real, pattern)
    return _normalize_macos_system_prefix(pattern)


def protect_antigravity(data, project):
    """Enforce AXIARCH §7.6 for Antigravity PreToolUse (protojson, exit 0).

    Antigravity fails open on non-zero exit codes, so every block and input
    validation failure must exit 0 with {"decision": "deny", "reason": "..."}.
    """
    import fnmatch
    try:
        tool_call = data.get('toolCall')
        if not isinstance(tool_call, dict):
            raise ValueError('Antigravity PreToolUse requires a toolCall object')
        name = tool_call.get('name')
        if not isinstance(name, str) or not name or '\x00' in name:
            raise ValueError('Antigravity PreToolUse requires a valid toolCall.name')
        if name not in ('write_file', 'write_to_file'):
            return _antigravity_allow()
        tool_args = tool_call.get('args')
        if not isinstance(tool_args, dict):
            raise ValueError('Antigravity PreToolUse requires a toolCall.args object')
        append_only = False
        if name == 'write_file':
            append_vals = [tool_args[k] for k in ('Append', 'append') if k in tool_args and tool_args[k] is not None]
            overwrite_vals = [tool_args[k] for k in ('Overwrite', 'overwrite') if k in tool_args and tool_args[k] is not None]
            if any(not isinstance(v, bool) for v in append_vals + overwrite_vals):
                raise ValueError('write_file Append/Overwrite flags must be booleans')
            if len(set(append_vals)) > 1 or len(set(overwrite_vals)) > 1:
                raise ValueError('conflicting Append/Overwrite flags in write_file')
            append_only = any(append_vals) and not any(overwrite_vals)
            path_keys = ('Path', 'path')
        else:
            path_keys = ('TargetFile', 'targetFile', 'Path', 'path')
        raw_paths = [tool_args[k] for k in path_keys if k in tool_args and tool_args[k] is not None]
        if not raw_paths:
            raise ValueError(f'{name} requires a non-empty target path')
        if any(not isinstance(p, str) or not p or '\x00' in p for p in raw_paths):
            raise ValueError(f'{name} target path must be a non-empty string without NUL')
        if len(set(raw_paths)) > 1:
            raise ValueError(f'conflicting path arguments in {name}')
        resolved_project = active_project(data, project)
        project_real = os.path.realpath(resolved_project)
        artifact_raw, artifact_real = _safe_artifact_root(data, project_real)
        base = working_directory(data, resolved_project)
        raw_path = raw_paths[0]
        # Check both POSIX filesystem semantics (full_clean / target_real) and
        # lexical normalization (full_norm) to defend against tools using filepath.Clean / path.resolve.
        full_path = os.path.join(base, raw_path)
        full_clean = full_path.rstrip('/') or '/'
        full_norm = os.path.normpath(full_clean)
        target_real = os.path.realpath(full_clean)
        if append_only and _safe_append_target(
                full_clean, raw_path, base, resolved_project, project_real,
                artifact_raw=artifact_raw, artifact_real=artifact_real):
            return _antigravity_allow()
        if (artifact_real and '..' not in Path(raw_path).parts
                and not os.path.islink(full_clean) and not os.path.islink(full_norm)):
            parent_real = os.path.realpath(os.path.dirname(full_norm) or '/')
            norm_real = os.path.realpath(full_norm)
            allowed_art = (artifact_raw, artifact_real)
            if (_is_within_directory(parent_real, artifact_real)
                    and _is_within_directory(target_real, artifact_real)
                    and _is_within_directory(norm_real, artifact_real)
                    and _has_no_symlink_under(full_clean, artifact_real, allowed_art)
                    and _has_no_symlink_under(full_norm, artifact_real, allowed_art)):
                return _antigravity_allow()
        existing_reals = _collect_existing_reals(full_path)
        if not existing_reals:
            return _antigravity_allow()
        patterns = read_allowlist(resolved_project, 'antigravity')
        if all(
            any(fnmatch.fnmatchcase(real_candidate, _normalize_allow_pattern(pattern, project_real))
                for pattern in patterns)
            for real_candidate in existing_reals
        ):
            return _antigravity_allow()
        reason = (
            f"AXIARCH.md Anti-Full-Overwrite: 既存ファイル '{full_path}' を {name} で全面書き換えしようとしています。"
            "差分編集には edit_file（または replace_file_content）を使用してください。"
            "意図的な全面置換には記録されたユーザー明示承認が必要です。既存の承認範囲を確認し、不足する場合だけ承認を求め、"
            ".agents/axiarch-overwrite-allow.txt に承認済みパスを追加してください。 / "
            f"AXIARCH.md Anti-Full-Overwrite: file '{full_path}' already exists; use edit_file (or replace_file_content) "
            "for diff-based edits instead of full overwrite. Intentional full replacement requires recorded explicit user "
            "approval. Check the existing authorization scope, ask only when approval is missing, and add the approved path "
            "to .agents/axiarch-overwrite-allow.txt."
        )
        return _antigravity_deny(reason)
    except OSError as error:
        return _antigravity_deny(f'Axiarch Write guard blocked operation: {error.strerror or type(error).__name__}')
    except (ValueError, TypeError) as error:
        return _antigravity_deny(f'Axiarch Write guard blocked operation: {error}')


def protect_patch(data, project):
    import fnmatch
    existing_reals = []
    for path in patch_destinations(data, project):
        for real_candidate in _collect_existing_reals(path):
            if real_candidate not in existing_reals:
                existing_reals.append(real_candidate)
    if not existing_reals:
        return 0  # Creation and focused updates need no overwrite exception.
    patterns = read_allowlist(project, 'codex')
    project_real = os.path.realpath(project)
    for real_candidate in existing_reals:
        if not any(fnmatch.fnmatchcase(real_candidate,
                _normalize_allow_pattern(pattern, project_real)) for pattern in patterns):
            reason = ('AXIARCH.md Anti-Full-Overwrite: apply_patch add/move destination already exists; '
                      'use a focused Update File diff. / 新規作成・移動先が既存です。差分編集を使ってください。 '
                      'Intentional replacement requires recorded approval and the Codex allowlist. / '
                      '意図した置換は承認を記録しCodexの許可リストへ指定してください。')
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse',
                              'permissionDecision': 'deny', 'permissionDecisionReason': reason}}))
            print(reason, file=sys.stderr)
            return 2
    return 0


def write_existing_reals(data, project):
    """Collect deduplicated existing real paths for Claude/legacy Write targets."""
    tool_input = data.get('tool_input')
    if not isinstance(tool_input, dict):
        raise ValueError('Write event requires a tool_input object')
    raw_path = tool_input.get('file_path')
    if not isinstance(raw_path, str) or not raw_path or '\x00' in raw_path:
        raise ValueError('Write target file_path must be a non-empty string without NUL')
    base = working_directory(data, project)
    return _collect_existing_reals(os.path.join(base, raw_path))


def read_utf8_stdin():
    """Read the wire bytes strictly, regardless of stdio decoding preferences."""
    try:
        return sys.stdin.buffer.read().decode('utf-8')
    except UnicodeDecodeError:
        # Neither replacement nor surrogateescape may silently repair input.
        # Do not expose bytes or nearby user text through an exception excerpt.
        raise ValueError('hook input must be valid UTF-8') from None


def payload(text):
    data = strict_json(text) if text.strip() else {}
    if not isinstance(data, dict):
        raise ValueError('hook input must be a JSON object')
    return data


def session_id(data):
    # Validate native identity even with an intentional override. An inherited
    # parent runtime variable must not hide malformed input or another agent's
    # own session (for example Claude launched from a Codex shell).
    ids = [identifier(data[key]) for key in ('session_id', 'sessionId', 'conversationId') if key in data]
    if len(set(ids)) > 1:
        raise ValueError('conflicting session_id/sessionId/conversationId')
    explicit = os.environ.get('AXIARCH_SESSION_ID')
    if explicit:
        return identifier(explicit)
    if ids:
        return ids[0]
    if is_antigravity_payload(data):
        fallback = os.environ.get('ANTIGRAVITY_CONVERSATION_ID')
    else:
        fallback = os.environ.get('CODEX_THREAD_ID')
    return identifier(fallback) if fallback else ''


def optional_nonneg_int(data, field):
    if field not in data or data[field] is None:
        return ''
    value = data[field]
    if type(value) is not int or value < 0:
        raise ValueError(f'{field} must be a nonnegative integer')
    return str(value)


def invocation_gate(data):
    """Gate Antigravity PreInvocation to turn-start calls (invocationNum == 0)."""
    if 'invocationNum' not in data:
        return 'run'
    value = data['invocationNum']
    if type(value) is not int or value < 0:
        raise ValueError('invocationNum must be a nonnegative integer')
    return 'run' if value == 0 else 'skip'


def use_short(args):
    """Cache affects verbosity only. Invalid input falls back to full output."""
    try:
        if not re.fullmatch(r'[0-9]{1,10}', args.ttl) or int(args.ttl) > 2147483647:
            raise ValueError('TTL must be decimal seconds from 0 to 2147483647')
        ttl = int(args.ttl)
        if not ttl:
            return False
        project_key = os.path.realpath(args.project) if args.project else ''
        key = hashlib.sha1(f'{project_key}:{args.session or "legacy"}'.encode()).hexdigest()[:12]
        directory = Path(os.environ.get('TMPDIR') or '/tmp')
        path = directory / f'axiarch-reminder-{key}.timestamp'
        current = int(time.time())
        previous = None
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except FileNotFoundError:
            pass
        else:
            with os.fdopen(fd, 'rb') as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
                    raise ValueError('cache must be a private regular file')
                raw = stream.read(33).strip()
                if re.fullmatch(rb'[0-9]{1,12}', raw):
                    previous = int(raw)
            if not args.force_full and previous is not None and 0 <= current - previous < ttl:
                return True
        fd, temporary = tempfile.mkstemp(prefix='.axiarch-reminder-', dir=directory)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as stream:
                stream.write(str(current) + '\n')
                stream.flush(); os.fsync(stream.fileno())
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
        return False
    except OSError as error:
        print(f'Axiarch reminder cache: {error.strerror or type(error).__name__}; use full reminder.', file=sys.stderr)
        return False
    except ValueError as error:
        print(f'Axiarch reminder cache: {error}; use full reminder.', file=sys.stderr)
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('normalize', 'session', 'prompt', 'emit', 'cache', 'protect-patch', 'protect-antigravity', 'project', 'allow-patterns', 'existing-paths', 'write-agent', 'detect-format', 'invocation-gate', 'event-name', 'step-idx', 'initial-num-steps'))
    parser.add_argument('--event', choices=('SessionStart', 'UserPromptSubmit', 'PreInvocation'))
    parser.add_argument('--format', choices=('claude', 'antigravity'), default='claude')
    parser.add_argument('--project', default='')
    parser.add_argument('--session', default='')
    parser.add_argument('--ttl', default='1800')
    parser.add_argument('--force-full', action='store_true')
    parser.add_argument('--agent', choices=('claude', 'codex', 'antigravity'))
    parser.add_argument('--normalize', action='store_true')
    parser.add_argument('--count', action='store_true')
    parser.add_argument('--index', type=int)
    args = parser.parse_args()
    if args.mode == 'cache':
        print('true' if use_short(args) else 'false')
        return
    if args.mode == 'allow-patterns':
        project_real = os.path.realpath(args.project) if args.normalize and args.project else ''
        for pattern in read_allowlist(args.project, args.agent):
            print(_normalize_allow_pattern(pattern, project_real) if args.normalize else pattern)
        return
    text = read_utf8_stdin()
    if args.mode == 'emit':
        if args.format == 'antigravity':
            print(json.dumps({'injectSteps': [{'systemMessage': {'systemMessage': text}}]}, ensure_ascii=True))
            return
        if not args.event:
            raise ValueError('event required for context output')
        print(json.dumps({'hookSpecificOutput': {'hookEventName': args.event, 'additionalContext': text}}))
        return
    data = payload(text)
    if args.mode == 'detect-format':
        print('antigravity' if is_antigravity_payload(data) else 'claude')
        return
    if args.mode == 'invocation-gate':
        print(invocation_gate(data))
        return
    if args.mode == 'event-name':
        has_agy_ev = 'hookEventName' in data
        has_claude_ev = 'hook_event_name' in data
        if has_agy_ev and has_claude_ev and data['hookEventName'] != data['hook_event_name']:
            raise ValueError('conflicting hookEventName and hook_event_name')
        name = data['hookEventName'] if has_agy_ev else data.get('hook_event_name', '')
        if not isinstance(name, str) or '\x00' in name:
            raise ValueError('hook event name must be a string without NUL')
        print(name)
        return
    if args.mode == 'step-idx':
        print(optional_nonneg_int(data, 'stepIdx'))
        return
    if args.mode == 'initial-num-steps':
        print(optional_nonneg_int(data, 'initialNumSteps'))
        return
    if args.mode == 'existing-paths':
        reals = write_existing_reals(data, args.project)
        if args.count:
            print(len(reals))
            return
        if args.index is not None:
            if args.index < 0 or args.index >= len(reals):
                raise ValueError('existing-paths index out of range')
            sys.stdout.write(reals[args.index] + '.')
            return
        for real_path in reals:
            print(real_path)
        return
    if args.mode == 'write-agent':
        print(write_agent(data, args.project))
        return
    if args.mode == 'project':
        # Bash command substitution discards trailing newlines; preserve the
        # exact path through a final sentinel removed by each shell caller.
        print(active_project(data, args.project) + '.')
        return
    if args.mode == 'protect-patch':
        sys.exit(protect_patch(data, args.project))
    if args.mode == 'protect-antigravity':
        sys.exit(protect_antigravity(data, args.project))
    if args.mode == 'normalize':
        # Validate raw input before Bash can discard NUL bytes. ASCII JSON also
        # transports escaped control characters without changing their meaning.
        print(json.dumps(data))
    elif args.mode == 'session':
        print(session_id(data))
    else:
        has_prompt = 'prompt' in data
        has_last = 'lastUserInput' in data
        if has_prompt and has_last and data['prompt'] != data['lastUserInput']:
            raise ValueError('conflicting prompt and lastUserInput')
        prompt = data['prompt'] if has_prompt else data.get('lastUserInput', '')
        if not isinstance(prompt, str) or '\x00' in prompt:
            raise ValueError('prompt must be a string without NUL')
        print(prompt)


if __name__ == '__main__':
    try:
        main()
    except OSError as error:
        print(f'Axiarch hook input: {error.strerror or type(error).__name__}', file=sys.stderr)
        sys.exit(2)
    except (ValueError, TypeError) as error:
        print(f'Axiarch hook input: {error}', file=sys.stderr)
        sys.exit(2)
