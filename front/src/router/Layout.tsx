import { Suspense, useEffect } from 'react'
import { Outlet } from 'react-router-dom'
import { init } from '@/setup'
import Navbar from '@/components/navbar/Navbar'
import useLocale from '@/modules/services/locale/useLocale'

function RootLayout() {
  const { locale, t } = useLocale()

  useEffect(() => {
    void init()
  }, [])

  useEffect(() => {
    document.documentElement.lang = locale
    document.title = t('pages.documentTitle')
  }, [locale, t])

  return (
    <>
      <Navbar />
      <main>
        <Outlet />
      </main>
    </>
  )
}

function LazyPage({ children }: { children: React.ReactNode }) {
  const { t } = useLocale()

  return (
    <Suspense
      fallback={
        <div
          className="spinner"
          role="status"
          aria-label={t('pages.loading')}
        ></div>
      }
    >
      {children}
    </Suspense>
  )
}

export { LazyPage, RootLayout }
