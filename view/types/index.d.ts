/** A record as `organum` describes it: what it says of it, and where it came from. */
export type Rec = {
  title: string
  about?: string
  bad?: boolean
  marked?: { by: string; when: string; reason: string; replacement: string } | null
  falls?: string[]
  /** `null` if this project doesn't describe the record, such as somebody else's. */
  sources?: { words: string; url?: string; file?: string }[] | null
  compared?: [text: string, doubt: boolean][]
  unseen?: boolean
  unknown?: string[]
}

/** One statement. The mod draws it and decides nothing. */
export type View = {
  sentence: string
  holds: boolean
  kind: 'good' | 'bad' | 'doubt' | 'none'
  head: string
  says: string
  asked: boolean
  ranges: string[]
  assumes: [definition: string, text: string][] | null
  records: Rec[]
  certified: [text: string, doubt: boolean][]
  lean: string[]
}

/** What `organum show --pane` prints. Without `text`, there is nothing to draw yet. */
export type Said = { stale: boolean; text?: string; links?: Record<string, View> }

/** What is known of one message, and how the project's files stood then. */
export type Answer = { stamp: string } & (
  | { state: 'shown'; text: string; links: Record<string, View>; canCheck: boolean }
  /** `waiting` for the turn to end, `closed` for the person to run the check, or `failed`. */
  | { state: 'waiting' }
  | { state: 'closed' }
  | { state: 'failed' }
)

export type Opened = { message: string; to: string }

declare module 'claude-code' {
  interface PluginState {
    'organum-panel': { answers: Shaped<Record<string, Answer>>; opened: Shaped<Opened | null> }
  }
}
