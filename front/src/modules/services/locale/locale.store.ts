import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { Locale, LocaleState } from '@/types'
import { detectLocale, isLocale } from '@/utils'

export const localeStore = create<LocaleState>()(
  persist(
    (set) => ({
      locale: detectLocale(navigator.languages),
      setLocale(locale: Locale) {
        set({ locale })
      }
    }),
    {
      name: 'locale-storage',
      partialize: ({ locale }) => ({ locale }),
      merge: (stored, state) => {
        const locale = (stored as Partial<LocaleState> | undefined)?.locale
        return isLocale(locale) ? { ...state, locale } : state
      }
    }
  )
)
