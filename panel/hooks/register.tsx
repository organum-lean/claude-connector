// The mod decides nothing. Which sentence holds, and in which words, is what `organum` says. This only draws it.
import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Answer, Opened, View } from '../types'

const PANE = 'organum'
const answers = atom({ plugin: 'organum-panel', key: 'answers' } as const, {}, { shape: 'answers-1' })
const opened = atom({ plugin: 'organum-panel', key: 'opened' } as const, null, { shape: 'opened-1' })

const LINK = /\[((?:[^[\]]|\[[^[\]]*\])*)\]\((?:organum:|https:\/\/organum\.invalid\/)[^\s()]*\)/g
/** The message while nothing is confirmed: no link, and no check mark. */
const plain = (text: string) => text.replace(LINK, '$1').replace(/ ?[✓✔✅]/g, '')

/** The project at this folder, above it, or the only one directly inside it. */
async function project($: EngineInterface) {
  const has = (d: string) => $.fs.exists(`${d}/organum.toml`)
  const cwd = await $.session.cwd()
  for (let d = cwd; d; d = d.slice(0, d.lastIndexOf('/'))) if (await has(d)) return d
  const inside: string[] = []
  for (const f of await $.fs.list(cwd)) if (f.kind === 'dir' && (await has(`${cwd}/${f.name}`))) inside.push(`${cwd}/${f.name}`)
  return inside.length === 1 ? inside[0] : undefined
}

const asking = new Set<string>()

async function ask($: EngineInterface, at: string, message: string) {
  if (asking.has(message)) return
  asking.add(message)
  let answer: Answer = { failed: true }
  try {
    const ran = await $.process.run(['organum', 'show', '--text'], { cwd: at, stdin: message, timeoutMs: 60_000 })
    if (ran.exitCode === 0) answer = { failed: false, ...(JSON.parse(ran.stdout) as { text: string; links: Record<string, View> }) }
  } catch {
    // no `organum` to run, or it gave no JSON: the message stays without marks
  }
  await update($, answers, all => ({ ...Object.fromEntries(Object.entries(all).slice(-49)), [message]: answer }))
  asking.delete(message)
}

async function open($: EngineInterface, view: View, by: Opened['by']) {
  await update($, opened, () => ({ view, by }))
  await $.ui.open({ id: PANE, title: 'Organum' })
}

export const register: Register = on => {
  on('ui.render', { component: 'AssistantMessage' }, async ($, e, next) => {
    const message = e.props.text
    if (!message.includes('](organum:')) return next(e)
    const at = await project($)
    if (!at) return next(e)

    const answer = (await read($, answers))[message]
    if (!answer) $.clock.after(0, () => void ask($, at, message))  // a drawing may not write, so ask from outside it
    if (!answer || answer.failed) return next({ ...e, props: { ...e.props, text: plain(message) } })

    const { Box, Button, Markdown } = $.ui.resolve(e)
    const linked = Object.entries(answer.links)

    return (
      <Box flexDirection="column" gap={1}>
        <Markdown
          key="answer"
          text={answer.text}
          pressableLinks={linked.map(([to]) => to)}
          onLinkPress={link => open($, answer.links[link.href]!, 'sentence')}
        />
        {linked.map(([to, view], i) => (
          <Button key={`open-${i}`} label={`Organum: ${view.sentence}`} onPress={() => open($, view, 'button')} />
        ))}
      </Box>
    )
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    const now = await read($, opened)
    if (!now) return <Text dimColor>Click a confirmed sentence in an answer.</Text>
    const { view, by } = now

    return (
      <Box flexDirection="column" gap={1}>
        <Text bold>{view.sentence}</Text>
        <Text color={view.holds ? 'success' : 'warning'}>{view.words}</Text>
        {view.lean ? <Text>{view.lean}</Text> : null}
        <Text dimColor>Opened by a click on the {by}.</Text>
      </Box>
    )
  })
}
