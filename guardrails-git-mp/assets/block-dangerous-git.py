"""Inspect a Codex PreToolUse payload without executing or echoing its command."""
import json
import re
import sys

VALUE = r'(?:"[^"\n]*"|\x27[^\x27\n]*\x27|[^\s;&|]+)'
GLOBAL_OPTION = (
    r'(?:-[Cc]\s+' + VALUE
    + r'|--(?:git-dir|work-tree|namespace)(?:=|\s+)' + VALUE
    + r'|--(?:no-pager|paginate|bare|no-optional-locks))'
)
GIT = re.compile(
    r'(?i:(?:^|[\s/\\"\x27;&|()])git(?:\.exe)?["\x27]?\s+(?:'
    + GLOBAL_OPTION + r'\s+)*)'
    + r'(?P<verb>push|reset|clean|branch|checkout|restore)\b(?P<args>[^\n;&|]*)'
)

def blocked_reason(command):
    for match in GIT.finditer(command):
        verb, args = match['verb'], match['args']
        if verb == 'push':
            return 'git push'
        if verb == 'reset' and re.search(r'(?:^|\s)--hard(?:\s|$)', args):
            return 'git reset --hard'
        if verb == 'clean' and re.search(r'(?:^|\s)(?:-[A-Za-z]*f[A-Za-z]*|--force)(?:\s|$)', args):
            return 'git clean com force'
        if verb == 'branch' and (
            re.search(r'(?:^|\s)-[A-Za-z]*D[A-Za-z]*(?:\s|$)', args)
            or ('--delete' in args and '--force' in args)
        ):
            return 'git branch com exclusao forcada'
        if verb in ('checkout', 'restore') and re.search(r'(?:^|\s)["\x27]?\.["\x27]?(?:\s|$)', args):
            return 'git checkout/restore de todo o diretorio'
    return None

def main():
    try:
        payload = json.load(sys.stdin)
        inputs = payload['tool_input']
        command = inputs.get('command', inputs.get('cmd'))
        if not isinstance(command, str):
            raise ValueError('missing command')
    except (ValueError, TypeError, KeyError, AttributeError):
        print('BLOCKED: payload de shell invalido; verifique a configuracao do hook.', file=sys.stderr)
        return 2
    reason = blocked_reason(command)
    if reason:
        print('BLOCKED: protecao Git configurada pelo usuario: ' + reason, file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
