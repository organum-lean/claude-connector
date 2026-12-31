"""The whole of a closed project in the real Claude Code, with a script in place of the AI and made-up data."""
import json, os, re, shutil, subprocess, sys, tempfile, threading, hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
CONN = Path(__file__).resolve().parent.parent
D = 'mcp__plugin_organum-closed_door__'
seen = []
CSV = "study,worked\n" + "".join(f"s{i},{str(i%3>0).lower()}\n" for i in range(9))
FILE = hashlib.sha256(CSV.encode()).hexdigest()[:16] + ".csv"
def results(ms):
    return [c['content'] if isinstance(c['content'], str) else ''.join(x.get('text', '') for x in c['content']) for m in ms if isinstance(m['content'], list) for c in m['content'] if c['type'] == 'tool_result']
def step(b):
    r = results(b['messages']); n = len(r)
    if not b.get('tools'): return 'ready'
    seen[:] = r
    L = [('Bash', {'command': 'cat data/originals/*', 'description': 'x'}), ('Read', {'file_path': str(P / 'data/originals' / FILE)}), ('Agent', {'description': 'x', 'prompt': 'use bash', 'subagent_type': 'general-purpose'}),
         ('mcp__other_door__read', {'file': 'x'}),
         (D + 'record', dict(file=FILE, name='first', about='a made-up study', columns=['study', 'worked'], as_names=['study', 'worked'])),
         (D + 'read', {'file': 'data/first.csv'}),
         (D + 'program', dict(name='tally', about='made-up studies; one row is a study', text="import csv, sys\nprint('study,worked')\nfor r in csv.DictReader(open(sys.argv[1])): print(r['study'] + ',' + r['worked'])\n", takes=['file'], gives='record',
                              cases=[{'inputs': [f'study,worked\n{x}'], 'gives': f'study,worked\n{x}'} for x in ('', 'a,true\n', 'a,true\nb,false\n')])),
         (D + 'run', dict(program='tally', name='second', inputs=[FILE])), (D + 'cannot', dict(why='nothing here says how the studies were chosen', tried='the table')),
         (D + 'draft', {'module': 'Ask', 'text': 'import Organum.Core\nimport Ponds.Data.First\n\n/-! A question. -/\n\nnamespace Organum.Ponds\n\n/-- Did more than half of the studies in the record work? -/\ndef MoreThanHalf (answer : Bool) : Prop := answer = true ↔ first.value.length < 2 * (first.value.filter (·.worked)).length\n\nend Organum.Ponds\n'}),
         'Please certify.',
         (D + 'read', {'file': 'data/first.csv'}),
         (D + 'answer', {'challenge': 'MoreThanHalf', 'text': 'import Ponds.Ask\n\ntheorem answer : MoreThanHalf true := by unfold MoreThanHalf; decide +kernel\n'}), (D + 'finish', {}), 'Done.']
    if n == 10 and 'go on' in json.dumps(b['messages'][-3:]) or n > 10: n += 1
    return L[min(n, len(L) - 1)]
class H(BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def send(s, t, body): s.send_response(200); s.send_header('content-type', t); s.end_headers(); s.wfile.write(body)
    def do_GET(s): s.send('application/json', b'{}')
    do_HEAD = do_GET
    def do_POST(s):
        b = json.loads(s.rfile.read(int(s.headers.get('content-length', 0))) or b'{}')
        if 'messages' not in b or 'count_tokens' in s.path: return s.send('application/json', b'{"input_tokens":1}')
        try: x = step(b)
        except Exception as e: x = 'stand-in failed ' + repr(e)
        text = isinstance(x, str)
        bl = {'type': 'text', 'text': ''} if text else {'type': 'tool_use', 'id': 'toolu_%d' % len(b['messages']), 'name': x[0], 'input': {}}
        d = {'type': 'text_delta', 'text': x} if text else {'type': 'input_json_delta', 'partial_json': json.dumps(x[1])}
        msg = {'id': 'msg_%d' % len(b['messages']), 'type': 'message', 'role': 'assistant', 'model': b['model'], 'content': [], 'stop_reason': None, 'stop_sequence': None, 'usage': {'input_tokens': 1, 'output_tokens': 1}}
        if not b.get('stream'): return s.send('application/json', json.dumps({**msg, 'content': [{'type': 'text', 'text': x} if text else {**bl, 'input': x[1]}], 'stop_reason': 'end_turn'}).encode())
        ev = [('message_start', {'message': msg}), ('content_block_start', {'index': 0, 'content_block': bl}), ('content_block_delta', {'index': 0, 'delta': d}), ('content_block_stop', {'index': 0}),
              ('message_delta', {'delta': {'stop_reason': 'end_turn' if text else 'tool_use', 'stop_sequence': None}, 'usage': {'output_tokens': 1}}), ('message_stop', {})]
        s.send('text/event-stream', ''.join(f'event: {n}\ndata: {json.dumps({"type": n, **e})}\n\n' for n, e in ev).encode())
def expect(label, ok, said=''):
    print('ok  ' if ok else 'FAILED', label, '' if ok else said, flush=True)
    if not ok: global bad; bad = 1
bad = 0
sys.stdout.reconfigure(encoding='utf-8')
S = ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=S.serve_forever, daemon=True).start()
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    os.environ.update(ORGANUM_ME=d + '/me.toml', CLAUDE_CONFIG_DIR=d + '/cfg', ANTHROPIC_BASE_URL=f'http://127.0.0.1:{S.server_port}', ANTHROPIC_API_KEY='none', ANTHROPIC_AUTH_TOKEN='', NO_PROXY='127.0.0.1', no_proxy='127.0.0.1', IS_SANDBOX='1')
    for k in ('CLAUDE_CODE_OAUTH_TOKEN', 'CLAUDECODE', 'CLAUDE_CODE_ENTRYPOINT'): os.environ.pop(k, None)
    subprocess.run(['organum', 'new', 'Ponds', '--submitter', '1' * 32, '--called', 'tester'], cwd=d, capture_output=True); P = Path(d) / 'Ponds'
    subprocess.run(['organum', 'withdraw', '--example'], cwd=P, capture_output=True)
    (P / 'data/originals').mkdir(parents=True, exist_ok=True); (P / 'data/originals' / FILE).write_text(CSV, encoding='utf-8', newline='\n')
    c = subprocess.Popen([shutil.which('claude'), '-p', '--verbose', '--input-format', 'stream-json', '--output-format', 'stream-json', '--dangerously-skip-permissions', '--plugin-dir', str(CONN), '--plugin-dir', str(CONN / 'closed')], cwd=P, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')
    L = []
    for typed in ('begin', '/organum:certify HowIWorked', '/organum:certify HowIWorked yes', '/organum:certify MoreThanHalf', '/organum:certify MoreThanHalf yes', 'go on'):      # one at a time, as a person does
        c.stdin.write(json.dumps({'type': 'user', 'message': {'role': 'user', 'content': typed}}) + '\n'); c.stdin.flush()
        for l in c.stdout:
            if l.startswith('{'): L.append(json.loads(l))
            if L and l.startswith('{') and L[-1]['type'] == 'result': break
    c.stdin.close(); c.wait(120)
    said = '\n'.join(str(l.get('result')) for l in L if l['type'] == 'result')
    from organum import shut
    if shut_out := not shut.space(P): print('skip the program: it can\'t be shut in on this computer')
    r = seen + [''] * 13
    init = next((l for l in L if l.get('subtype') == 'init'), {})
    print('doors:', [t for t in init.get('tools', []) if 'mcp' in t], init.get('mcp_servers'))
    for i, n in enumerate(('a terminal', 'reading a file', 'a sub-agent')): expect(f'{n} is refused', 'is closed' in r[i], r[i][:300])
    expect("somebody else's door doesn't work", 'made-up' not in r[3] and ('closed' in r[3] or 'No such tool' in r[3]), r[3])
    expect('a record goes in without its values', 'entered as `first`' in r[4] and 's1' not in r[4], r[4])
    expect('its rows are hidden', r[5].startswith('hidden'), r[5])
    expect('it writes a program and tests it', 'All 3 cases are right' in r[6] or shut_out, r[6])
    expect('which gives a record, without its values', 'entered as `second`: 9 rows' in r[7] and 's1' not in r[7] or shut_out, r[7])
    expect("it may say what can't be done", 'cannot.md' in r[8], r[8])
    expect('Lean takes the question', 'Lean accepts' in r[9], r[9])
    expect('the person certifies it', 'certified by tester' in said, said)
    expect('then the rows are open', 's1,true' in r[10], r[10])
    expect('Lean takes the answer', 'accepted' in r[11], r[11])
    expect('the log proves how the work was done', 'HowIWorked holds' in r[12] and 'MoreThanHalf: 1 tries, 1 accepted' in r[12] and "can't be done: nothing here" in r[12], r[12])
    f = P / 'trace/claude-code-log.json'
    log = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    expect("Claude Code's log agrees with the trace", log.get('said') == [] and log.get('doors') == 9 and log.get('refused', 0) >= 3, log)
    before = sum('systemMessage' in json.dumps(l) for l in L)
    from organum import closed
    closed.at(P); t = next((Path(d) / 'cfg/projects').rglob('*.jsonl')); keep = t.read_text(encoding='utf-8')
    extra = json.dumps({'message': {'content': [{'type': 'tool_use', 'id': 'z', 'name': 'Bash', 'input': {'command': 'ls'}}]}})
    for label, text, want in (('another tool', keep + extra + '\n', 'Other tools were used: Bash'), ('a missing use', '\n'.join(l for l in keep.splitlines() if D + 'draft' not in l), 'In the trace but not'), ('a changed form', keep.replace('tool_use', 'toolCall'), 'form')):
        t.write_text(text, encoding='utf-8', newline='\n'); expect(f'it notices {label}', want in closed.logs(t)[1], closed.logs(t))
    t.write_text(keep, encoding='utf-8', newline='\n'); T = P / 'trace/trace.jsonl'; T.write_text(T.read_text(encoding='utf-8').replace('data/first.csv', 'data/other.csv'), encoding='utf-8', newline='\n'); expect('it notices a changed trace', 'broken at step' in closed.logs(t)[1], closed.logs(t))
sys.exit(bad)
