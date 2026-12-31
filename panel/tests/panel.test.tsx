import { expect, mock, test } from 'claude-code/testing'

const TO = 'https://organum.invalid/T.a?1'
const MESSAGE = 'So [five a visit](organum:a).'
const DRAWN = `So [five a visit ✓](${TO}).`
const VIEW = { name: 'T.a', words: 'Proved', holds: true, lean: 'mean = 5', sentence: 'five a visit', lines: [] }

const message = { plugin: 'organum-panel', component: 'AssistantMessage', props: { text: MESSAGE, isFirstOfReply: true } } as const
const pane = {
  plugin: 'organum-panel',
  component: 'Pane',
  requestId: 'organum',
  props: { title: 'Organum', isFocused: false, bodyColumns: 60, placement: 'dock', scroll: { offset: 0, bodyRows: 30 }, view: {} },
} as const

type On = Parameters<Extract<Parameters<typeof test>[1], (...args: never[]) => unknown>>[1]

/** A stand-in for the engine and for `organum`, in a project at /p or outside one. */
function world(on: On, { inside = true, exitCode = 0 } = {}) {
  const ran: string[][] = []
  const clock = mock.clock(on)
  on('session.cwd', () => ({ value: '/p' }))
  on('fs.exists', (_, e) => ({ value: inside && e.path.endsWith('/p/organum.toml') }))
  on('fs.list', () => ({ value: [] }))
  on('process.run', (_, e) => {
    ran.push([...e.argv])
    return { value: { exitCode, stdout: exitCode ? '' : JSON.stringify({ text: DRAWN, links: { [TO]: VIEW } }), stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
  })
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.render', ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>{e.component === 'AssistantMessage' ? e.props.text : ''}</Text>
  })
  /** Lets the question to `organum` run, and waits for what it writes. */
  const settle = () => clock.advance(1)
  return { ran, settle }
}

for (const surface of ['terminal', 'desktop', 'vscode'] as const) {
  test(`${surface}: no mark while organum runs, then its text, and a press opens the pane`, async ($, on) => {
    const { ran, settle } = world(on)
    const first = await $.ui.mount({ ...message, surface })
    expect((await first.find({ type: 'Text' }))?.text).toBe('So five a visit.')
    await settle()

    const ui = await $.ui.mount({ ...message, surface })
    expect((await ui.find({ key: 'answer' }))?.props.text).toBe(DRAWN)
    expect(ran).toEqual([['organum', 'show', '--text']])

    await ui.press({ key: 'open-0' })
    const open = await $.ui.mount({ ...pane, surface })
    expect(await open.find({ type: 'Text', text: /Proved/ })).toBeDefined()
    expect(await open.find({ type: 'Text', text: /mean = 5/ })).toBeDefined()
  })
}

test('if organum fails, no mark is shown', async ($, on) => {
  const { settle } = world(on, { exitCode: 1 })
  await $.ui.mount({ ...message, surface: 'vscode' })
  await settle()
  const ui = await $.ui.mount({ ...message, surface: 'vscode' })
  expect((await ui.find({ type: 'Text' }))?.text).toBe('So five a visit.')
})

test('outside an Organum project the message is left alone and nothing runs', async ($, on) => {
  const { ran } = world(on, { inside: false })
  const ui = await $.ui.mount({ ...message, surface: 'vscode' })
  expect((await ui.find({ type: 'Text' }))?.text).toBe(MESSAGE)
  expect(ran).toEqual([])
})
