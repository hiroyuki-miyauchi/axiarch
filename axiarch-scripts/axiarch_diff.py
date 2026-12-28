#!/usr/bin/env python3
"""Read-only Git diff measurement for the optional PostToolUse/PostInvocation hook."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True


def git(root, *args, allowed=(0,), data=None, config=()):
    # Measure the explicitly selected checkout, not a caller's alternate Git
    # directory/index/config. Keep overrides process-local and suppress optional
    # writes, prompts and lazy object downloads during this observation.
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1', GIT_OPTIONAL_LOCKS='0',
               GIT_TERMINAL_PROMPT='0', GIT_NO_LAZY_FETCH='1')
    options = [arg for setting in config for arg in ('-c', setting)]
    # An unsupported --no-lazy-fetch is an explicit unassessed result, rather
    # than silently ignoring an environment flag and invoking a remote helper.
    result = subprocess.run(['git', '--no-pager', '--no-lazy-fetch', '-c', 'core.fsmonitor=false',
                             '-C', str(root), *options, *args],
                            input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10,
                            env=env)
    if result.returncode not in allowed:
        raise ValueError('Git measurement failed (' + args[0] + ')')
    return result


def filter_overrides(root):
    # --no-ext-diff/--no-textconv do not suppress worktree clean/process
    # conversion. Enumerate effective keys (including local includes and
    # worktree config), never command values, then disable each driver only for
    # this subprocess. A failed inventory must not fall through to git diff.
    raw = git(root, 'config', '--null', '--name-only', '--get-regexp',
              r'^filter\..*\.(clean|smudge|process|required)$', allowed=(0, 1)).stdout
    if raw and not raw.endswith(b'\0'):
        raise ValueError('Incomplete Git filter inventory')
    drivers = set()
    for key in raw.split(b'\0'):
        if not key:
            continue
        name = os.fsdecode(key)
        if not re.fullmatch(r'filter\..+\.(clean|smudge|process|required)', name) or any(
                ord(c) < 32 or ord(c) == 127 or c == '=' for c in name):
            raise ValueError('Unsupported Git filter configuration key')
        drivers.add(name.rsplit('.', 1)[0])
    return [driver + suffix for driver in sorted(drivers)
            for suffix in ('.clean=', '.smudge=', '.process=', '.required=false')]


def threshold(name, default):
    value = os.environ.get(name, str(default))
    if not re.fullmatch(r'[0-9]{1,10}', value) or int(value) > 2147483647:
        raise ValueError(name + ' must be decimal 0..2147483647 (1..10 digits)')
    return int(value)


def untracked_lines(root, relative):
    """Never follow a listed symlink, including a replaced parent directory."""
    parts = relative.split('/')
    if any(part in ('', '.', '..') for part in parts):
        raise ValueError('Invalid untracked path')
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in parts[:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory)
            directory = child
        before = os.stat(parts[-1], dir_fd=directory, follow_symlinks=False)
        if stat.S_ISLNK(before.st_mode):
            return 0  # The link is one changed file, never its target's content.
        if not stat.S_ISREG(before.st_mode):
            raise ValueError('Unsupported untracked file type')
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(fd, 'rb') as stream:
            opened = os.fstat(stream.fileno())
            if not stat.S_ISREG(opened.st_mode) or (before.st_dev, before.st_ino) != (opened.st_dev, opened.st_ino):
                raise ValueError('Untracked file changed during measurement')
            lines = size = 0
            binary = False
            last = b''
            while True:
                chunk = stream.read(65536)
                if not chunk:
                    break
                size += len(chunk)
                lines += chunk.count(b'\n')
                binary = binary or b'\x00' in chunk
                last = chunk[-1:]
            after = os.fstat(stream.fileno())
            if (opened.st_size, opened.st_mtime_ns, opened.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns):
                raise ValueError('Untracked file changed during measurement')
            return 0 if binary else lines + int(size > 0 and last != b'\n')
    finally:
        os.close(directory)


def measure(project, include_untracked):
    root_output = git(project, 'rev-parse', '--show-toplevel').stdout
    root = Path(os.fsdecode(root_output[:-1] if root_output.endswith(b'\n') else root_output)).resolve()
    try:
        Path(project).resolve().relative_to(root)
    except ValueError as exc:
        raise ValueError('Selected project is outside the resolved Git worktree') from exc
    filters = filter_overrides(root)
    head = git(root, 'rev-parse', '--verify', '-q', 'HEAD^{commit}', allowed=(0, 1, 128))
    if head.returncode == 0:
        baseline = head.stdout.strip().decode('ascii')
    else:
        # Only a symbolic HEAD whose branch does not exist is an unborn branch.
        reference = os.fsdecode(git(root, 'symbolic-ref', '-q', 'HEAD').stdout.rstrip(b'\n'))
        missing = git(root, 'show-ref', '--verify', '--quiet', reference, allowed=(0, 1))
        if missing.returncode != 1:
            raise ValueError('HEAD cannot be inspected')
        baseline = git(root, 'hash-object', '-t', 'tree', '--stdin', data=b'').stdout.strip().decode('ascii')
    raw = git(root, 'diff', '--numstat', '-z', '--no-ext-diff', '--no-textconv', '--no-renames',
              '--ignore-submodules=none', baseline, '--', config=filters).stdout
    lines = files = 0
    if raw and not raw.endswith(b'\0'):
        raise ValueError('Incomplete Git diff statistics')
    for entry in raw.split(b'\0'):
        if not entry:
            continue
        fields = entry.split(b'\t', 2)
        if len(fields) != 3 or not fields[2]:
            raise ValueError('Invalid Git diff statistics')
        for count in fields[:2]:
            if count != b'-' and not re.fullmatch(rb'[0-9]+', count):
                raise ValueError('Invalid Git line count')
            lines += 0 if count == b'-' else int(count)
        files += 1
    if include_untracked:
        raw = git(root, 'ls-files', '--others', '--exclude-standard', '-z').stdout
        if raw and not raw.endswith(b'\0'):
            raise ValueError('Incomplete untracked file list')
        for name in raw.split(b'\0'):
            if name:
                files += 1
                lines += untracked_lines(root, os.fsdecode(name))
    return lines, files


def _notice_path(project, session):
    project_real = os.path.realpath(project) if project else ''
    key = hashlib.sha1(f'{os.getuid()}:{project_real}:{session or "legacy"}'.encode('utf-8')).hexdigest()[:12]
    directory = Path(os.environ.get('TMPDIR') or '/tmp')
    return directory / f'axiarch-diff-notice-{key}.json'


def _verify_private_regular(path):
    info = os.lstat(path)
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
        raise ValueError('diff notice cache must be a private regular file')


def _clear_notice(project, session):
    path = _notice_path(project, session)
    try:
        _verify_private_regular(path)
        path.unlink()
    except FileNotFoundError:
        pass


def _parse_optional_step(name):
    raw = os.environ.get(name, '')
    if not raw:
        return None
    if not re.fullmatch(r'[0-9]{1,10}', raw) or int(raw) > 2147483647:
        raise ValueError(f'{name} must be a nonnegative integer')
    return int(raw)


def _write_notice(project, session, mode, reason, step_idx=None):
    path = _notice_path(project, session)
    try:
        _verify_private_regular(path)
    except FileNotFoundError:
        pass
    normalized_mode = mode if mode in ('warn', 'block') else 'warn'
    payload = {'mode': normalized_mode, 'reason': reason}
    if step_idx is not None:
        payload['stepIdx'] = step_idx
    fd, temporary = tempfile.mkstemp(prefix='.axiarch-diff-notice-', dir=path.parent)
    try:
        os.chmod(temporary, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            stream.write(json.dumps(payload, ensure_ascii=True) + '\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _consume_notice(project, session):
    path = _notice_path(project, session)
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    try:
        with os.fdopen(fd, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
                raise ValueError('diff notice cache must be a private regular file')
            raw = stream.read(65536).decode('utf-8')
        data = json.loads(raw)
        if not isinstance(data, dict) or data.get('mode') not in ('warn', 'block') or not isinstance(data.get('reason'), str):
            raise ValueError('invalid diff notice payload')
        step_idx = data.get('stepIdx')
        if step_idx is not None and (type(step_idx) is not int or step_idx < 0):
            raise ValueError('invalid diff notice stepIdx')
        return data
    finally:
        try:
            _verify_private_regular(path)
            path.unlink()
        except (OSError, ValueError):
            pass


def emit_antigravity_invocation(mode, reason):
    steps = [{'systemMessage': {'systemMessage': reason}}]
    payload = {'injectSteps': steps}
    if mode == 'block':
        steps.append({'errorMessage': {'userMessage': reason}})
        payload['terminationBehavior'] = 'terminate'
    print(json.dumps(payload, ensure_ascii=True))
    print('[axiarch:diff-guard] ' + reason, file=sys.stderr)
    return 0


def emit(mode, reason):
    if mode == 'block':
        print(json.dumps({'decision': 'block', 'reason': reason}, ensure_ascii=True))
        code = 2
    else:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': reason}}, ensure_ascii=True))
        code = 0
    print('[axiarch:diff-guard] ' + reason, file=sys.stderr)
    return code


def main():
    mode = os.environ.get('AXIARCH_DIFF_GUARD_MODE', 'warn')
    hook_format = os.environ.get('AXIARCH_DIFF_HOOK_FORMAT', 'claude')
    hook_event = os.environ.get('AXIARCH_DIFF_HOOK_EVENT', '')
    hook_session = os.environ.get('AXIARCH_DIFF_HOOK_SESSION', '')
    if mode == 'off' or os.environ.get('AXIARCH_DIFF_GUARD_ALLOW') == '1':
        if hook_format == 'antigravity':
            print('{}')
        return 0
    if os.environ.get('AXIARCH_DIFF_CLEAR_NOTICE') == '1':
        if os.name != 'posix':
            return 0
        project = os.environ.get('CLAUDE_PROJECT_DIR') or str(Path(__file__).resolve().parent.parent)
        try:
            _clear_notice(project, hook_session)
        except (OSError, ValueError):
            pass
        return 0
    if os.name != 'posix':
        reason = ('[DIFF GUARD UNASSESSED] 差分量を確認できません。小差分・正常とは判定していません。'
                  'Diff size is unassessed, not a successful small-diff result: '
                  'AXIARCH_PLATFORM_UNSUPPORTED: use Linux Python inside WSL 2. '
                  'WindowsではWSL 2内のLinux Pythonを使用してください。')
        effective_mode = mode if mode in ('warn', 'block') else 'warn'
        if hook_format == 'antigravity':
            if hook_event == 'PostInvocation':
                return emit_antigravity_invocation(effective_mode, reason)
            print('{}')
            print('[axiarch:diff-guard] ' + reason, file=sys.stderr)
            return 0
        return emit(effective_mode, reason)
    project = os.environ.get('CLAUDE_PROJECT_DIR') or str(Path(__file__).resolve().parent.parent)
    if hook_format == 'antigravity' and hook_event == 'PostInvocation':
        try:
            if os.environ.get('AXIARCH_DIFF_INPUT_ERROR'):
                raise ValueError('hook input or active project unresolved; no alternate checkout inspected')
            initial_steps = _parse_optional_step('AXIARCH_DIFF_INITIAL_NUM_STEPS')
            cache_dir = _notice_path(project, hook_session).parent
            if not (os.path.isdir(cache_dir) and os.access(cache_dir, os.W_OK | os.X_OK)):
                raise ValueError('diff notice cache directory unavailable')
            notice = _consume_notice(project, hook_session)
            if not notice:
                print('{}')
                return 0
            # Discard stale notices staged before this turn began (e.g. a cancelled prior turn).
            notice_step = notice.get('stepIdx')
            if initial_steps is not None and notice_step is not None and notice_step < initial_steps:
                print('{}')
                return 0
            return emit_antigravity_invocation(notice['mode'], notice['reason'])
        except OSError as exc:
            reason = ('[DIFF GUARD UNASSESSED] 差分量を確認できません。小差分・正常とは判定していません。'
                      'Diff size is unassessed, not a successful small-diff result: '
                      + (exc.strerror or type(exc).__name__))
            return emit_antigravity_invocation(mode if mode in ('warn', 'block') else 'warn', reason)
        except (ValueError, json.JSONDecodeError) as exc:
            reason = ('[DIFF GUARD UNASSESSED] 差分量を確認できません。小差分・正常とは判定していません。'
                      'Diff size is unassessed, not a successful small-diff result: ' + str(exc))
            return emit_antigravity_invocation(mode if mode in ('warn', 'block') else 'warn', reason)
    try:
        if os.environ.get('AXIARCH_DIFF_INPUT_ERROR'):
            raise ValueError('hook input or active project unresolved; no alternate checkout inspected')
        if mode not in ('warn', 'block'):
            mode = 'warn'
            raise ValueError('AXIARCH_DIFF_GUARD_MODE must be warn, block or off')
        max_lines = threshold('AXIARCH_DIFF_GUARD_MAX_LINES', 400)
        max_files = threshold('AXIARCH_DIFF_GUARD_MAX_FILES', 20)
        include = os.environ.get('AXIARCH_DIFF_GUARD_INCLUDE_UNTRACKED', '1')
        if include not in ('0', '1'):
            raise ValueError('AXIARCH_DIFF_GUARD_INCLUDE_UNTRACKED must be 0 or 1')
        lines, files = measure(project, include == '1')
        if lines <= max_lines and files <= max_files:
            if hook_format == 'antigravity':
                try:
                    _clear_notice(project, hook_session)
                except (OSError, ValueError):
                    pass
                print('{}')
            return 0
        reason = (f'Axiarch diff guard: Changed lines={lines}/{max_lines}, files={files}/{max_files}. '
                  '現在の差分が大きくなっています。解決済みのセッション記録先で意図・範囲・検証方針を確認し、必要なら分割してください。'
                  '記録先は axiarch-scripts/axiarch-task-state.sh --mode path --session ID で確認します。'
                  'Review intent, scope and verification in the resolved session records; split changes when appropriate. '
                  'This is a post-edit observation; it does not undo the edit or establish rule loading.')
    except subprocess.TimeoutExpired:
        reason = ('[DIFF GUARD UNASSESSED] 差分量を確認できません。小差分・正常とは判定していません。'
                  'Diff size is unassessed, not a successful small-diff result: Git measurement timed out')
    except OSError as exc:
        reason = ('[DIFF GUARD UNASSESSED] 差分量を確認できません。小差分・正常とは判定していません。'
                  'Diff size is unassessed, not a successful small-diff result: '
                  + (exc.strerror or type(exc).__name__))
    except ValueError as exc:
        reason = ('[DIFF GUARD UNASSESSED] 差分量を確認できません。小差分・正常とは判定していません。'
                  'Diff size is unassessed, not a successful small-diff result: ' + str(exc))
    if hook_format == 'antigravity':
        # Never set overwriteResult on PostToolUse (it replaces the tool output).
        # Stage the notice so the immediately following PostInvocation injects it,
        # without clobbering the legacy cache when the session identifier is invalid.
        if os.environ.get('AXIARCH_DIFF_SESSION_INVALID') != '1' and not (
                os.environ.get('AXIARCH_DIFF_INPUT_ERROR') == '1' and not hook_session):
            try:
                step_idx = _parse_optional_step('AXIARCH_DIFF_STEP_IDX')
                _write_notice(project, hook_session, mode, reason, step_idx=step_idx)
            except OSError as cache_exc:
                print(f'[axiarch:diff-guard] cache error: {cache_exc.strerror or type(cache_exc).__name__}', file=sys.stderr)
            except ValueError as cache_exc:
                print(f'[axiarch:diff-guard] cache error: {cache_exc}', file=sys.stderr)
        print('{}')
        print('[axiarch:diff-guard] ' + reason, file=sys.stderr)
        return 0
    return emit(mode, reason)


if __name__ == '__main__':
    sys.exit(main())
