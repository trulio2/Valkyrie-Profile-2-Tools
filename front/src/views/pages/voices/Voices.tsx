import IoC from '@/modules/ioc'
import useLocale from '@/modules/services/locale/useLocale'
import { type IVoicesService, SERVICES } from '@/types'

export default function Voices() {
  const { t } = useLocale()
  const voicesService = IoC.getOrCreateInstance<IVoicesService>(SERVICES.VOICES)

  const { title, intro, bullets, docs } = voicesService.getVoicesData()

  return (
    <section className="tool-page">
      <h1>{t(title)}</h1>
      <p className="tool-intro">{t(intro)}</p>

      <ul className="tool-bullets">
        {bullets.map((bullet, index) => (
          <li key={index}>{t(bullet.text)}</li>
        ))}
      </ul>

      <div className="tool-docs">
        <h2>{t('components.toolPage.reference')}</h2>
        <ul>
          {docs.map((doc) => (
            <li key={doc.href}>
              <a
                href={doc.href}
                target="_blank"
                rel="noreferrer"
                className="link"
              >
                {t(doc.label)}
              </a>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
