import useLocale from '@/modules/services/locale/useLocale'
import type { Status } from './disc'

type PatchStatusProps = {
  status: Status | null
  progress: number | null
}

export default function PatchStatus({ status, progress }: PatchStatusProps) {
  const { t } = useLocale()

  return (
    <>
      {progress !== null && (
        <progress className="patch-progress" value={progress} />
      )}
      {status && (
        <p
          className={`patch-status${status.kind ? ` ${status.kind}` : ''}`}
          role="status"
        >
          {t(status.text, status.values)}
        </p>
      )}
    </>
  )
}
