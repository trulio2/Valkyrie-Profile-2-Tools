import IoC from '@/modules/ioc'
import { type ILocaleService, SERVICES } from '@/types'

export default function useLocale() {
  const localeService = IoC.getOrCreateInstance<ILocaleService>(SERVICES.LOCALE)

  return {
    locale: localeService.getLocale(),
    setLocale: localeService.setLocale,
    t: localeService.getTranslation
  }
}
