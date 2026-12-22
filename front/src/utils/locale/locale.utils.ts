import type { ITranslations, Locale, MessageValues } from '@/types'
import { enUS, ptBR, svSE } from './languages'

export const DEFAULT_LOCALE: Locale = 'en-US'

export const locales: Record<Locale, ITranslations> = {
  'en-US': enUS,
  'pt-BR': ptBR,
  'sv-SE': svSE
}

export const localeNames: Record<Locale, string> = {
  'en-US': 'English',
  'pt-BR': 'Português',
  'sv-SE': 'Svenska'
}

export function isLocale(value: unknown): value is Locale {
  return typeof value === 'string' && Object.hasOwn(locales, value)
}

const baseOf = (language: string) => language.toLowerCase().split('-')[0]

export function detectLocale(languages: readonly string[]): Locale {
  const supported = Object.keys(locales) as Locale[]
  for (const language of languages) {
    const match = supported.find(
      (locale) => baseOf(locale) === baseOf(language)
    )
    if (match) return match
  }
  return DEFAULT_LOCALE
}

export function interpolate(message: string, values?: MessageValues): string {
  return message.replace(/\{([^}]+)\}/g, (_, key: string) =>
    String(values?.[key] ?? '')
  )
}

export function resolve(
  translations: ITranslations,
  path: string
): string | null {
  let current: unknown = translations
  for (const key of path.split('.')) {
    if (current && typeof current === 'object' && Object.hasOwn(current, key)) {
      current = (current as Record<string, unknown>)[key]
    } else {
      return null
    }
  }
  return typeof current === 'string' ? current : null
}
