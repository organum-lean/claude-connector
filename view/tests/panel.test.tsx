import { expect, mock, test } from 'claude-code/testing'

const TO = 'https://organum.invalid/T.a?1'
const MESSAGE = 'So [five a visit](organum:a).'
const DRAWN = `So [five a visit ✓](${TO}).`
const PLAIN = 'So five a visit.'
const VIEW = {
  sentence: 'five a visit', holds: true, kind: 'good', head: 'Proved', says: 'five were heard.', asked: false, ranges: [],
  assumes: [['mean', 'IF every visit is alike.']], certified: [], lean: ['mean frogs = 5'],
  records: [{
    title: 'counts, retracted', about: 'Frogs at a pond', bad: true, falls: ['b: another claim'],
    marked: { by: 'Ann', when: '2026-12-29', reason: 'it broke', replacement: 'counts2' },
    sources: [{ words: 'counted by ear' }, { words: 'https://example.org/a', url: 'https://example.org/a' }, { words: 'the copy that was saved', file: 'data/originals/x.pdf' }],
    compared: [['Not yet compared with its source', true]], unseen: false, unknown: [],
  }],
}

const message = { plugin: 'organum-panel', component: 'AssistantMessage', props: { text: MESSAGE, isFirstOfReply: true } } as const
const pane = {
  plugin: 'organum-panel',
  component: 'Pane',
  requestId: 'organum',
  props: { title: 'Organum', isFocused: false, bodyColumns: 60, placement: 'inline', scroll: { offset: 0, bodyRows: 30 }, view: {} },
} as const

type On = Parameters<Extract<Parameters<typeof test>[1], (...args: never[]) => unknown>>[1]

/** A stand-in for the engine and for `organum`, in a project at /p or outside one. */
function world(on: On, now: { inside?: boolean; closed?: boolean; stale?: boolean; exitCode?: number } = {}) {
  const world = { inside: true, closed: false, stale: false, exitCode: 0, changed: 1, ...now }
  const ran: { argv: string[]; cwd?: string; stdin?: string }[] = []
  const clock = mock.clock(on)
  on('session.cwd', () => ({ value: '/p' }))
  /** The engine hands a path on in the machine's own form: on Windows with a drive and backslashes. */
  const posix = (path = '') => path.replaceAll('\\', '/')
  on('fs.exists', (_, e) => ({ value: (world.inside && posix(e.path).endsWith('/p/organum.toml')) || (world.closed && posix(e.path).endsWith('/.organum/closed')) }))
  on('fs.list', (_, e) => ({ value: posix(e.path).endsWith('/p') ? [{ name: 'organum.toml', kind: 'file', size: 1, mtimeMs: world.changed, isLink: false }] : [] }))
  on('process.run', (_, e) => {
    ran.push({ argv: [...e.argv], cwd: e.init?.cwd, stdin: e.init?.stdin })
    const checks = !e.argv.includes('--no-check')
    if (checks) world.stale = false
    const said = { stale: world.stale, text: world.stale ? 'So [five a visit ✗ out of date](' + TO + ').' : DRAWN, links: { [TO]: VIEW } }
    return { value: { exitCode: world.exitCode, stdout: world.exitCode ? '' : JSON.stringify(said), stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
  })
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('turn.start', (_, e) => ({ turnId: e.turnId }))
  on('turn.complete', (_, e) => ({ text: '' }))
  on('ui.render', ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>{e.component === 'AssistantMessage' ? e.props.text : ''}</Text>
  })
  /** Lets the question run, and waits for what it writes. */
  const settle = async () => {
    for (let i = 0; i < 5; i++) await clock.advance(1)
  }
  return { world, ran, clock, settle }
}

for (const surface of ['terminal', 'desktop', 'vscode'] as const) {
  test(`${surface}: no mark while organum runs, then its text, and a click opens the pane`, async ($, on) => {
    const { ran, settle } = world(on)
    const first = await $.ui.mount({ ...message, surface })
    expect((await first.find({ type: 'Text' }))?.text).toBe(PLAIN)
    await settle()

    const ui = await $.ui.mount({ ...message, surface })
    expect((await ui.find({ key: 'answer' }))?.props.text).toBe(DRAWN)
    expect(await ui.find({ type: 'Button' })).toBeUndefined()
    expect(ran.length).toBe(1)
    expect(ran[0]?.stdin).toBe(MESSAGE)
    expect(ran[0]?.argv).toEqual(['organum', 'show', '--pane', '--in', '/p'])

    await ui.press({ key: 'answer', link: { href: TO } })
    const open = await $.ui.mount({ ...pane, surface })
    for (const words of [/✓ Proved/, /IF every visit is alike\. \(definition mean\)/, /✗ counts, retracted/, /Marked as wrong by Ann, 2026-12-29: it broke/, /Replaced by counts2/, /• b: another claim/, /counted by ear/, /\(data\/originals\/x\.pdf\)/, /five were heard/])
      expect(await open.find({ type: 'Text', text: words })).toBeDefined()
    expect((await open.find({ type: 'Text', text: /✗ counts/ }))?.props.color).toBe('error')
    expect((await open.find({ type: 'Link' }))?.props.href).toBe('https://example.org/a')
    expect((await open.find({ type: 'Code' }))?.props.source).toBe('mean frogs = 5')
  })
}

test('if organum fails, no mark is shown', async ($, on) => {
  const { settle } = world(on, { exitCode: 1 })
  await $.ui.mount({ ...message, surface: 'vscode' })
  await settle()
  const ui = await $.ui.mount({ ...message, surface: 'vscode' })
  expect((await ui.find({ type: 'Text' }))?.text).toBe(PLAIN)
})

test('outside an Organum project the message is left alone and nothing runs', async ($, on) => {
  const { ran, settle } = world(on, { inside: false })
  const ui = await $.ui.mount({ ...message, surface: 'vscode' })
  await settle()
  expect((await ui.find({ type: 'Text' }))?.text).toBe(MESSAGE)
  expect(ran).toEqual([])
})

test('a closed project is never checked unless the person presses the button', async ($, on) => {
  const { ran, settle, world: now } = world(on, { closed: true, stale: true })
  await $.ui.mount({ ...message, surface: 'vscode' })
  await settle()
  await $.turn.complete({ turnId: 't', reason: 'answer', answer: '' } as never)
  await settle()
  const ui = await $.ui.mount({ ...message, surface: 'vscode' })
  expect((await ui.find({ key: 'answer' }))?.props.text).toMatch(/out of date/)
  expect(ran.length).toBeGreaterThan(0)
  expect(ran.every(r => r.argv.includes('--no-check'))).toBe(true)

  await ui.press({ key: 'check' })
  await settle()
  expect(ran.at(-1)?.argv.includes('--no-check')).toBe(false)
  expect(ran.at(-1)?.cwd).not.toBe('/p')
  const after = await $.ui.mount({ ...message, surface: 'vscode' })
  expect((await after.find({ key: 'answer' }))?.props.text).toBe(DRAWN)
  expect(await after.find({ key: 'check' })).toBeUndefined()
  expect(now.closed).toBe(true)
})

test('during a turn no check runs and nothing is marked; at its end it is asked again, with a check', async ($, on) => {
  const { ran, settle } = world(on, { stale: true })
  await $.turn.start({ turnId: 't' } as never)
  await $.ui.mount({ ...message, surface: 'vscode' })
  await settle()
  const during = await $.ui.mount({ ...message, surface: 'vscode' })
  expect((await during.find({ type: 'Text' }))?.text).toBe(PLAIN)
  expect(ran.every(r => r.argv.includes('--no-check'))).toBe(true)

  await $.turn.complete({ turnId: 't', reason: 'answer', answer: '' } as never)
  await $.ui.mount({ ...message, surface: 'vscode' })
  await settle()
  const after = await $.ui.mount({ ...message, surface: 'vscode' })
  expect((await after.find({ key: 'answer' }))?.props.text).toBe(DRAWN)
  expect(ran.at(-1)?.argv.includes('--no-check')).toBe(false)
})

test('after a change in the project an old mark does not stay', async ($, on) => {
  const { ran, settle, clock, world: now } = world(on)
  await $.ui.mount({ ...message, surface: 'vscode' })
  await settle()
  const ui = await $.ui.mount({ ...message, surface: 'vscode' })
  await clock.advance(5000)
  expect(ran.length).toBe(1)

  now.changed = 2
  now.exitCode = 1
  await clock.advance(5000)
  await settle()
  expect((await ui.find({ type: 'Text' }))?.text).toBe(PLAIN)
  expect(ran.length).toBe(2)
})

test('one message drawn twice is asked once', async ($, on) => {
  const { ran, settle } = world(on)
  await $.ui.mount({ ...message, surface: 'vscode' })
  await $.ui.mount({ ...message, surface: 'vscode' })
  await settle()
  expect(ran.length).toBe(1)
})
