import { Link } from 'react-router-dom'
import useLocale from '@/modules/services/locale/useLocale'
import { runStore } from './run.store'

export default function RunElsewhere({ tool }: { tool: string }) {
  const { t } = useLocale()
  const running = runStore((state) => state.running)
  if (running === null || running === tool) return null
  return (
    <p className="patch-status">
      {t('components.runElsewhere.before')}{' '}
      <Link to={`/${running}`}>{t(`nav.${running}`)}</Link>
      {t('components.runElsewhere.after')}
    </p>
  )
}
