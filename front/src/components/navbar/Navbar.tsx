import { NavLink, Link } from 'react-router-dom'
import { runStore } from '@/components/patcher/run.store'
import useLocale from '@/modules/services/locale/useLocale'
import type { Locale } from '@/types'
import { localeNames } from '@/utils'

const links = [
  { to: '/', label: 'nav.home', end: true },
  { to: '/translation', label: 'nav.translation' },
  { to: '/glyphs', label: 'nav.glyphs' },
  { to: '/cheats', label: 'nav.cheats' },
  { to: '/voices', label: 'nav.voices' },
  { to: '/about', label: 'nav.about' },
  { to: '/changelog', label: 'nav.changelog' }
]

function RunMark({ tool }: { tool: string }) {
  const { t } = useLocale()
  const running = runStore((state) => state.running)
  const progress = runStore((state) => state.panels[tool]?.progress) as
    number | null | undefined
  if (running !== tool) return null
  return (
    <span className="navbar-run" title={t('nav.running')}>
      {typeof progress === 'number' && `${Math.floor(progress * 100)}%`}
    </span>
  )
}

export default function Navbar() {
  const { locale, setLocale, t } = useLocale()

  return (
    <header className="navbar">
      <Link to="/" className="navbar-brand">
        VP2 Tools
      </Link>
      <nav className="navbar-nav" aria-label={t('nav.label')}>
        <ul className="navbar-links">
          {links.map((link) => (
            <li key={link.to}>
              <NavLink
                to={link.to}
                end={link.end}
                className={({ isActive }) =>
                  `navbar-link${isActive ? ' active' : ''}`
                }
              >
                {t(link.label)}
                <RunMark tool={link.to.slice(1)} />
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
      <select
        className="navbar-locale"
        aria-label={t('nav.language')}
        value={locale}
        onChange={(event) => setLocale(event.target.value as Locale)}
      >
        {Object.entries(localeNames).map(([value, name]) => (
          <option key={value} value={value} lang={value}>
            {name}
          </option>
        ))}
      </select>
    </header>
  )
}
