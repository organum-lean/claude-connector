// The mod decides nothing. Which sentence holds, and in which words, is what `organum` says; what it assumes and rests on is what view.py
// reads for the page too. This only draws it. Nothing drawn here reaches Claude, and the mod gives Claude no tool, command or text.
import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register, Elements } from 'claude-code'

import type { Answer, Rec, Said, View } from '../types'

const PANE = 'organum'
const answers = atom({ plugin: 'organum-panel', key: 'answers' } as const, {}, { shape: 'answers-2' })
const opened = atom({ plugin: 'organum-panel', key: 'opened' } as const, null, { shape: 'opened-2' })

const LINK = /\[((?:[^[\]]|\[[^[\]]*\])*)\]\((?:organum:|https:\/\/organum\.invalid\/)[^\s()]*\)/g
/** The message while `organum` has not answered: no link, and no check mark. */
const plain = (text: string) => text.replace(LINK, '$1').replace(/ ?[✓✔✅]/g, '')
/** A Text takes no control characters but tab and newline. */
const clean = (text: string) => text.replace(/[\u0000-\u0008\u000B-\u001F\u007F-\u009F]/g, '')

/** The project at this folder, above it, or the only one directly inside it. */
async function project($: EngineInterface) {
  const has = (d: string) => $.fs.exists(`${d}/organum.toml`)
  const cwd = await $.session.cwd()
  for (let d = cwd; d; d = d.slice(0, Math.max(0, d.search(/[\\/][^\\/]*$/)))) if (await has(d)) return d
  const inside: string[] = []
  for (const f of await $.fs.list(cwd)) if (f.kind === 'dir' && (await has(`${cwd}/${f.name}`))) inside.push(`${cwd}/${f.name}`)
  return inside.length === 1 ? inside[0] : undefined
}

/** The plugin organum-closed leaves this file. Claude then has only Organum's tools, so the mod runs no check of its own accord. */
const isClosed = ($: EngineInterface, at: string) => $.fs.exists(`${at}/.organum/closed`)

/** Changes whenever a file that the answer could depend on does. */
async function stampOf($: EngineInterface, at: string) {
  const found: string[] = []
  const walk = async (dir: string) => {
    for (const f of await $.fs.list(dir)) {
      if (f.kind === 'dir' && !['.lake', '.git', '.organum', '.claude', 'node_modules'].includes(f.name)) await walk(`${dir}/${f.name}`)
      if (f.kind === 'file') found.push(`${dir}/${f.name} ${f.size} ${f.mtimeMs}`)
    }
  }
  await walk(at)
  // What a check writes: the person may have run one in a terminal.
  if (await $.fs.exists(`${at}/.organum`))
    for (const f of await $.fs.list(`${at}/.organum`)) if (f.name === 'last.json' || f.name === 'again.json') found.push(`${f.name} ${f.size} ${f.mtimeMs}`)
  return found.sort().join('\n')
}

// A reload starts these again, which costs one question more and nothing else.
const asking = new Set<string>()
let line: Promise<unknown> = Promise.resolve()
let inTurn = false
let watching = false
/** How the files stood after the last check this mod ran: a second one would say the same. */
let checkedAt = ''

async function said($: EngineInterface, at: string, message: string, check: boolean): Promise<Said | undefined> {
  const root = $.plugin.root
  try {
    // The working directory is the plugin's own, so that no file in the project configures what runs.
    const ran = await $.process.run(
      ['uv', 'run', '--no-project', '--python', '3.13', 'python', `${root}/view.py`, at, 'panel', ...(check ? [] : ['--no-check'])],
      { cwd: root, stdin: message, timeoutMs: 600_000 },
    )
    return ran.exitCode === 0 ? (JSON.parse(ran.stdout) as Said) : undefined
  } catch {
    return undefined
  }
}

/** Asks `organum` about one message. `pressed` is the person asking for a check. One question runs at a time. */
function ask($: EngineInterface, at: string, message: string, pressed = false) {
  if (asking.has(message)) return
  asking.add(message)
  line = line.then(async () => {
    try {
      if (pressed) await update($, answers, ({ [message]: _, ...rest }) => rest)
      // Answered while this waited, for another drawing of the same message.
      else if ((await read($, answers))[message]) return
      const closed = await isClosed($, at)
      const before = await stampOf($, at)
      const check = pressed || (!closed && !inTurn && before !== checkedAt)
      const got = await said($, at, message, check)
      const stamp = check ? await stampOf($, at) : before
      if (check) checkedAt = stamp
      let answer: Answer = { state: 'failed', stamp }
      // Mid-turn a check is still to come, so nothing is shown before it.
      if (got?.stale && !closed && inTurn) answer = { state: 'waiting', stamp }
      else if (got?.text !== undefined) answer = { state: 'shown', stamp, text: got.text, links: got.links ?? {}, canCheck: closed && got.stale }
      else if (got?.stale && closed) answer = { state: 'closed', stamp }
      await update($, answers, all => ({ ...Object.fromEntries(Object.entries(all).slice(-49)), [message]: answer }))
    } finally {
      asking.delete(message)
    }
  }).catch(() => {})
}

/** Forgets what was said of files that have changed since, so that it is asked again. At a turn's end, also what waited for it. */
async function refresh($: EngineInterface, turnEnded = false) {
  // Nothing drawn, nothing to look at: outside a project this is where it ends.
  if (!Object.keys(await read($, answers)).length) return
  const at = await project($)
  if (!at) return
  const now = await stampOf($, at)
  const old = (a: Answer) => a.stamp !== now || (turnEnded && (a.state === 'waiting' || a.state === 'failed'))
  if (!Object.values(await read($, answers)).some(old)) return
  await update($, answers, all => Object.fromEntries(Object.entries(all).filter(([, a]) => !old(a))))
}

/** Outside the drawing, which may not write. */
function later($: EngineInterface, at: string, message: string) {
  $.clock.after(0, () => ask($, at, message))
  if (watching) return
  watching = true
  $.clock.every(5000, () => void refresh($))
}

function record(ui: Elements['vscode'], r: Rec) {
  const { Box, Text, Link } = ui
  return (
    <Box flexDirection="column" paddingLeft={1}>
      <Text bold color={r.bad ? 'error' : undefined}>{r.bad ? '✗' : '▪'} {clean(r.title)}</Text>
      {r.about ? <Text color={r.bad ? 'error' : undefined}>{clean(r.about)}</Text> : null}
      {r.marked ? <Text color="error">Marked as wrong by {clean(r.marked.by)}, {r.marked.when}: {clean(r.marked.reason)}</Text> : null}
      {r.marked?.replacement ? <Text>Replaced by {clean(r.marked.replacement)}</Text> : null}
      {r.falls?.length ? <Text color="error">What falls with it</Text> : null}
      {r.falls?.map(t => <Text color="error">• {clean(t)}</Text>)}
      {r.sources?.map(s =>
        s.url ? <Link href={s.url} label={clean(s.words)} /> : <Text dimColor>{clean(s.words)}{s.file && s.file !== s.words ? ` (${clean(s.file)})` : ''}</Text>,
      )}
      {r.sources && !r.sources.length ? <Text color="warning">No source is given</Text> : null}
      {r.compared?.map(([t, doubt]) => <Text color={doubt ? 'warning' : undefined} dimColor={!doubt}>{clean(t)}</Text>)}
      {r.unseen ? <Text color="warning">Nobody looked at it before it was entered</Text> : null}
      {r.unknown?.map(u => <Text color="warning">Not known: {clean(u)}</Text>)}
    </Box>
  )
}

export const register: Register = on => {
  on('turn.start', async ($, e, next) => {
    if (!e.agentId) inTurn = true
    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    const done = await next(e)
    if (!e.agentId) {
      inTurn = false
      await refresh($, true)
    }
    return done
  })

  on('ui.render', { component: 'AssistantMessage' }, async ($, e, next) => {
    const message = e.props.text
    if (!message.includes('](organum:')) return next(e)
    const at = await project($)
    if (!at) return next(e)

    const answer = (await read($, answers))[message]
    if (!answer) later($, at, message)
    const unmarked = () => next({ ...e, props: { ...e.props, text: plain(message) } })
    if (!answer || answer.state === 'waiting' || answer.state === 'failed') return unmarked()

    const { Box, Button, Markdown } = $.ui.resolve(e)
    const check = <Button key="check" label="Run organum check" onPress={() => ask($, at, message, true)} />
    if (answer.state === 'closed')
      return (
        <Box flexDirection="column" gap={1}>
          <Markdown text={plain(message)} />
          {check}
        </Box>
      )
    const open = async (to: string) => {
      await update($, opened, () => ({ message, to }))
      await $.ui.open({ id: PANE, title: 'Organum' })
      await refresh($)
    }

    return (
      <Box flexDirection="column" gap={1}>
        <Markdown key="answer" text={answer.text} pressableLinks={Object.keys(answer.links)} onLinkPress={link => open(link.href)} />
        {answer.canCheck ? check : null}
      </Box>
    )
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const ui = $.ui.resolve(e) as Elements['vscode']
    const { Box, Text, Code } = ui
    const now = await read($, opened)
    if (!now) return <Text dimColor>Click a linked sentence in an answer.</Text>
    const answer = (await read($, answers))[now.message]
    const at = await project($)
    if (!answer && at) later($, at, now.message)
    const view: View | undefined = answer?.state === 'shown' ? answer.links[now.to] : undefined
    if (!view) return <Text dimColor>{!answer ? 'Asking organum…' : 'Organum shows nothing for this sentence now.'}</Text>
    const color = view.kind === 'good' ? 'success' : view.kind === 'bad' ? 'error' : view.kind === 'doubt' ? 'warning' : undefined

    return (
      <Box flexDirection="column" gap={1}>
        <Text bold>{clean(view.sentence)}</Text>
        <Box flexDirection="column">
          <Text color={color}>{{ good: '✓', bad: '✗', doubt: '!', none: '▪' }[view.kind]} {clean(view.head)}</Text>
          {view.ranges.map(r => <Text>{clean(r)}</Text>)}
        </Box>
        {view.assumes ? (
          <Box flexDirection="column">
            <Text bold>{view.assumes.length ? 'It holds only' : 'What it assumes'}</Text>
            {view.assumes.map(([from, text]) => <Text>{clean(text)}{from ? ` (definition ${from})` : ''}</Text>)}
            {view.assumes.length ? null : <Text dimColor>No IF is written in the question or its definitions</Text>}
          </Box>
        ) : null}
        {view.records.length ? (
          <Box flexDirection="column" gap={1}>
            <Text bold>It rests on</Text>
            {view.records.map(r => record(ui, r))}
          </Box>
        ) : null}
        <Box flexDirection="column">
          <Text bold>{view.asked ? 'What was asked' : 'In words'}</Text>
          <Text>{clean(view.says)}</Text>
          {view.certified.map(([t, doubt]) => <Text color={doubt ? 'warning' : undefined} dimColor={!doubt}>{clean(t)}</Text>)}
        </Box>
        {view.lean.length ? (
          <Box flexDirection="column">
            <Text bold>In Lean</Text>
            <Code source={clean(view.lean.join('\n\n'))} language="lean" />
          </Box>
        ) : null}
      </Box>
    )
  })
}
