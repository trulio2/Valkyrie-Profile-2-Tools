import type { ILocaleService, Locale, MessageValues } from '@/types'
import { interpolate, locales, resolve } from '@/utils'
import { localeStore } from './locale.store'

export default class LocaleService implements ILocaleService {
  public getLocale(): Locale {
    return localeStore((state) => state.locale)
  }

  public setLocale(newLocale: Locale): void {
    const { setLocale } = localeStore.getState()

    setLocale(newLocale)
  }

  public getTranslation(key: string, values?: MessageValues): string {
    const message = resolve(locales[localeStore.getState().locale], key)

    if (!message) return key

    return interpolate(message, values)
  }
}
