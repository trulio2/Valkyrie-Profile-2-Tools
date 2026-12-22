import { NavLink, useRouteError } from 'react-router-dom'
import useLocale from '@/modules/services/locale/useLocale'

export default function ErrorPage() {
  const { t } = useLocale()
  const error = useRouteError()
  console.error(error)

  return (
    <section id="center">
      <h1 className="accent">{t('pages.error.title')}</h1>
      <p>{t('pages.error.description')}</p>
      <NavLink to="/" className="btn accent">
        {t('pages.error.goHome')}
      </NavLink>
    </section>
  )
}
