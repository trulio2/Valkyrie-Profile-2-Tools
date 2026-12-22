export interface IChangelogService {
  getEntries(): ChangelogEntry[]
}

export interface IChangelogRepository {
  getEntries(): ChangelogEntry[]
}

export type ChangeType = 'added' | 'changed' | 'fixed'

interface ChangelogItem {
  type: ChangeType
  text: string
}

export interface ChangelogEntry {
  version: string
  date: string
  items: ChangelogItem[]
}
