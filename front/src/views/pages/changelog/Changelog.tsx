import IoC from '@/modules/ioc'
import useLocale from '@/modules/services/locale/useLocale'
import { type IChangelogService, SERVICES } from '@/types'

function Changelog() {
  const { t } = useLocale()
  const changelogService = IoC.getOrCreateInstance<IChangelogService>(
    SERVICES.CHANGELOG
  )

  const entries = changelogService.getEntries()

  return (
    <section className="changelog">
      <h1>{t('pages.changelog.title')}</h1>
      <p className="changelog-sub">{t('pages.changelog.subtitle')}</p>

      <ol className="changelog-list">
        {entries.map((entry) => (
          <li key={entry.version} className="changelog-entry">
            <header className="changelog-header">
              <span className="changelog-version">v{entry.version}</span>
              <time className="changelog-date" dateTime={entry.date}>
                {entry.date}
              </time>
            </header>

            <ul className="changelog-items">
              {entry.items.map((item, index) => (
                <li key={index} className="changelog-item">
                  <span
                    className={`changelog-tag changelog-tag-${item.type}`}
                    aria-label={t(`pages.changelog.tags.${item.type}`)}
                  >
                    {t(`pages.changelog.tags.${item.type}`)}
                  </span>
                  <span className="changelog-text">{item.text}</span>
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ol>
    </section>
  )
}

export default Changelog
