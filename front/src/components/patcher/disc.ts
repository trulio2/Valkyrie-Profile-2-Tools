import type { Locale } from '@/types'
import { type Message, toMessage } from '@/utils'

type SavePicker = (options: {
  suggestedName: string
  types: { description: string; accept: Record<string, string[]> }[]
}) => Promise<FileSystemFileHandle>

export type Status = Message & { kind?: 'error' | 'success' }

const savePicker = (window as unknown as { showSaveFilePicker?: SavePicker })
  .showSaveFilePicker

export function errorStatus(error: unknown): Status {
  return { ...toMessage(error), kind: 'error' }
}

export function percentOf(done: number, total: number): number {
  return Math.floor((total ? done / total : 0) * 100)
}

export function megabytes(bytes: number, locale: Locale): string {
  return `${(bytes / 1e6).toLocaleString(locale, { maximumFractionDigits: 1 })} MB`
}

export function gigabytes(bytes: number, locale: Locale): string {
  return `${(bytes / 1e9).toLocaleString(locale, { maximumFractionDigits: 1 })} GB`
}

export async function chooseSaveHandle(
  suggestedName: string,
  description: string
): Promise<FileSystemFileHandle | null | undefined> {
  if (!savePicker) return null
  try {
    return await savePicker({
      suggestedName,
      types: [
        {
          description,
          accept: { 'application/octet-stream': ['.iso'] }
        }
      ]
    })
  } catch {
    return undefined
  }
}

export function saveBlob(name: string, blob: Blob) {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = name
  document.body.append(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 10 * 60 * 1000)
}
