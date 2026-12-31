/** One statement as `organum show` gives it. The mod draws it and decides nothing. */
export type View = {
  name: string
  words: string
  holds: boolean
  lean: string
  sentence: string
  lines: [mark: string, text: string, doubt: boolean][]
}

/** What `organum show --text` gave back for one message, or that it gave nothing. */
export type Answer = { failed: true } | { failed: false; text: string; links: Record<string, View> }

export type Opened = { view: View; by: 'sentence' | 'button' }

declare module 'claude-code' {
  interface PluginState {
    'organum-panel': { answers: Shaped<Record<string, Answer>>; opened: Shaped<Opened | null> }
  }
}
