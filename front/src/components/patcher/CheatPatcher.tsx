import { useEffect, useState } from 'react'
import DiscDrop from './DiscDrop'
import PatchStatus from './PatchStatus'
import RunElsewhere from './RunElsewhere'
import {
  chooseSaveHandle,
  errorStatus,
  percentOf,
  saveBlob,
  type Status
} from './disc'
import { claimRun, releaseRun, runStore, usePanelState } from './run.store'
import IoC from '@/modules/ioc'
import useLocale from '@/modules/services/locale/useLocale'
import {
  type CheatCatalog,
  type CheatEntry,
  type ICheatsService,
  type IPatchService,
  SERVICES
} from '@/types'

const TOOL = 'cheats'

function outputName(file: File): string {
  return `${file.name.replace(/\.iso$/i, '')}-cheats.iso`
}

export default function CheatPatcher() {
  const { locale, t } = useLocale()
  const cheatsService = IoC.getOrCreateInstance<ICheatsService>(SERVICES.CHEATS)
  const patchService = IoC.getOrCreateInstance<IPatchService>(SERVICES.PATCH)

  const [catalog, setCatalog] = useState<CheatCatalog | null | undefined>(
    undefined
  )
  const [picked, setPicked] = usePanelState<Set<string> | null>(
    TOOL,
    'picked',
    null
  )
  const [corruptSave, setCorruptSave] = usePanelState(
    TOOL,
    'corruptSave',
    false
  )
  const [file, setFile] = usePanelState<File | null>(TOOL, 'file', null)
  const [progress, setProgress] = usePanelState<number | null>(
    TOOL,
    'progress',
    null
  )
  const [status, setStatus] = usePanelState<Status | null>(TOOL, 'status', null)
  const running = runStore((state) => state.running)
  const busy = running === TOOL

  useEffect(() => {
    cheatsService
      .getCatalog()
      .then(setCatalog)
      .catch((error: Error) => {
        setCatalog(null)
        setStatus(errorStatus(error))
      })
  }, [cheatsService, setStatus])

  if (catalog === undefined) {
    return (
      <div
        className="spinner"
        role="status"
        aria-label={t('pages.loading')}
      ></div>
    )
  }
  if (catalog === null) {
    return status ? (
      <PatchStatus status={status} progress={null} />
    ) : (
      <p className="patch-status">{t('components.cheatPatcher.none')}</p>
    )
  }

  const antiCheat = catalog.antiCheat
  const textOf = (cheat: CheatEntry) =>
    catalog.translations?.[locale]?.[cheat.name] ?? cheat
  const chosen = picked ?? new Set([antiCheat])
  const needsAntiCheat = catalog.cheats.find(
    (cheat) => cheat.requiresAntiCheat && chosen.has(cheat.name)
  )
  const selected = new Set(chosen)
  if (needsAntiCheat) selected.add(antiCheat)
  const anyCheat = selected.size > 0

  function toggle(name: string, on: boolean) {
    const next = new Set(chosen)
    if (on) next.add(name)
    else next.delete(name)
    setPicked(next)
  }

  function toggleAll() {
    setPicked(
      anyCheat ? new Set() : new Set(catalog!.cheats.map((cheat) => cheat.name))
    )
  }

  async function create() {
    if (!file || !selected.size) return
    const name = outputName(file)
    const handle = await chooseSaveHandle(
      name,
      t('components.patcher.discImage')
    )
    if (handle === undefined || !claimRun(TOOL)) return
    setProgress(null)
    try {
      const plan = await cheatsService.plan(
        file,
        catalog!.cheats
          .map((cheat) => cheat.name)
          .filter((cheat) => selected.has(cheat)),
        selected.has(antiCheat) && corruptSave,
        (text, values) => setStatus({ text, values })
      )
      const blob = await patchService.writeTarget(
        file,
        plan.data,
        { options: {}, target: { size: file.size, sha256: '' }, ops: plan.ops },
        handle,
        (done, total) => {
          setProgress(total ? done / total : 0)
          setStatus({
            text: 'components.cheatPatcher.writing',
            values: { percent: percentOf(done, total) }
          })
        }
      )
      if (blob) saveBlob(name, blob)
      setStatus({
        text: blob
          ? 'components.cheatPatcher.saving'
          : 'components.cheatPatcher.saved',
        values: { count: plan.patches.length, name },
        kind: 'success'
      })
    } catch (error) {
      setStatus(errorStatus(error))
    } finally {
      setProgress(null)
      releaseRun(TOOL)
    }
  }

  return (
    <div className="patcher">
      <DiscDrop
        file={file}
        busy={busy}
        onChoose={(chosenFile) => {
          setFile(chosenFile)
          setStatus(null)
        }}
      />

      <fieldset className="patch-options" disabled={busy}>
        <p className="cheat-actions">
          <button type="button" className="btn" onClick={toggleAll}>
            {t(
              anyCheat
                ? 'components.cheatPatcher.disableAll'
                : 'components.cheatPatcher.enableAll'
            )}
          </button>
        </p>
        {catalog.cheats.map((cheat) => {
          const locked = cheat.name === antiCheat && Boolean(needsAntiCheat)
          return (
            <label key={cheat.name} className="patch-option">
              <input
                type="checkbox"
                checked={selected.has(cheat.name)}
                disabled={locked}
                onChange={(event) => toggle(cheat.name, event.target.checked)}
              />
              <span>
                <strong>{textOf(cheat).title}</strong>
                <small>
                  {locked
                    ? t('components.cheatPatcher.locked', {
                        name: textOf(needsAntiCheat!).title
                      })
                    : textOf(cheat).summary}
                </small>
              </span>
            </label>
          )
        })}
        {selected.has(antiCheat) && (
          <label className="patch-option">
            <input
              type="checkbox"
              checked={corruptSave}
              onChange={(event) => setCorruptSave(event.target.checked)}
            />
            <span>
              <strong>
                {t('components.patcher.options.corrupt-save.label')}
              </strong>
              <small>{t('components.patcher.options.corrupt-save.note')}</small>
            </span>
          </label>
        )}
      </fieldset>

      <p className="row">
        <button
          type="button"
          className="btn accent"
          disabled={!file || !anyCheat || running !== null}
          onClick={create}
        >
          {t('components.cheatPatcher.action')}
        </button>
      </p>
      <RunElsewhere tool={TOOL} />

      <PatchStatus status={status} progress={progress} />
    </div>
  )
}
