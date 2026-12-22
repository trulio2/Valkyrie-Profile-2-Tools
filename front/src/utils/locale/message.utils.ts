import type { MessageValues } from '@/types'

export type Message = { text: string; values?: MessageValues }

/** An error whose message is a translation key. */
export class MessageError extends Error {
  public values?: MessageValues

  constructor(text: string, values?: MessageValues) {
    super(text)
    this.values = values
  }
}

export function toMessage(error: unknown): Message {
  if (error instanceof MessageError) {
    return { text: error.message, values: error.values }
  }
  return { text: error instanceof Error ? error.message : String(error) }
}
