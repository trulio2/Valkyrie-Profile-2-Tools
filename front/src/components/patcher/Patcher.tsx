import { useEffect, useState } from 'react'
import DiscDrop from './DiscDrop'
import PatchStatus from './PatchStatus'
import RunElsewhere from './RunElsewhere'
import {
  chooseSaveHandle,
  errorStatus,
  gigabytes,
  megabytes,
  percentOf,
  saveBlob,
  type Status
} from './disc'
import { claimRun, releaseRun, runStore, usePanelState } from './run.store'
import IoC from '@/modules/ioc'
import useLocale from '@/modules/services/locale/useLocale'
import {
  type IPatchService,
  type Locale,
  type MessageValues,
  type PatchEntry,
  type PatchManifest,
  type PatchSource,
  SERVICES
} from '@/types'
import { detectLocale, MessageError } from '@/utils'

const UNSUPPORTED = 'components.patcher.unsupported'
const OPTIONS = 'components.patcher.options'
const KNOWN_OPTIONS = ['glyph-draw', 'corrupt-save']

function preferredPatch(patches: PatchEntry[], locale: Locale): number {
  const browser = navigator.languages
  const wanted = (
    locale === detectLocale(browser) ? browser : [locale, ...browser]
  ).map((language) => language.toLowerCase())
  for (const language of wanted) {
    const exact = patches.findIndex(
      (patch) => patch.language.toLowerCase() === language
    )
    if (exact >= 0) return exact
  }
  for (const language of wanted) {
    const base = language.split('-')[0]
    const near = patches.findIndex(
      (patch) => patch.language.toLowerCase().split('-')[0] === base
    )
    if (near >= 0) return near
  }
  return 0
}

type PatcherProps = {
  tool: string
  action: string
}

export default function Patcher({ tool, action }: PatcherProps) {
  const { locale, t } = useLocale()
  const patchService = IoC.getOrCreateInstance<IPatchService>(SERVICES.PATCH)

  const [patches, setPatches] = useState<PatchEntry[] | null>(null)
  const [selected, setSelected] = usePanelState<number | null>(
    tool,
    'selected',
    null
  )
  const [loaded, setLoaded] = useState<{
    path: string
    manifest: PatchManifest
  } | null>(null)
  const [file, setFile] = usePanelState<File | null>(tool, 'file', null)
  const [picked, setPicked] = usePanelState<Record<string, boolean>>(
    tool,
    'picked',
    {}
  )
  const [progress, setProgress] = usePanelState<number | null>(
    tool,
    'progress',
    null
  )
  const [status, setStatus] = usePanelState<Status | null>(tool, 'status', null)
  const running = runStore((state) => state.running)
  const busy = running === tool

  const current = selected ?? (patches ? preferredPatch(patches, locale) : 0)
  const entry = patches?.[current]
  const manifest =
    loaded && loaded.path === entry?.path ? loaded.manifest : null
  const choices = Object.fromEntries(
    (manifest?.options ?? []).map((option) => [
      option.id,
      picked[option.id] ?? option.default
    ])
  )

  useEffect(() => {
    patchService
      .getPatches()
      .then((all) =>
        setPatches(
          all.filter((patch) => (patch.tool ?? 'translation') === tool)
        )
      )
      .catch((error: Error) => {
        setPatches([])
        setStatus(errorStatus(error))
      })
  }, [patchService, tool, setStatus])

  useEffect(() => {
    if (!entry) return
    let current = true
    patchService
      .getManifest(entry)
      .then((manifest) => current && setLoaded({ path: entry.path, manifest }))
      .catch((error: Error) => current && setStatus(errorStatus(error)))
    return () => {
      current = false
    }
  }, [patchService, entry, setStatus])

  function choose(chosen: File) {
    setFile(chosen)
    setStatus(null)
  }

  function sizes(sources: PatchSource[]): string {
    return sources
      .map((source) =>
        t('components.patcher.supportedSource', {
          name: source.name,
          size: source.size.toLocaleString(locale)
        })
      )
      .join(', ')
  }

  function track(text: string, values?: MessageValues) {
    return (done: number, total: number) => {
      setProgress(total ? done / total : 0)
      setStatus({
        text,
        values: { ...values, percent: percentOf(done, total) }
      })
    }
  }

  async function create() {
    if (!file || !manifest || !entry) return
    const unsupported = new MessageError(UNSUPPORTED)
    const candidates = manifest.sources.filter(
      (source) => source.size === file.size
    )
    if (!candidates.length) {
      setStatus(errorStatus(unsupported))
      return
    }
    const handle = await chooseSaveHandle(
      manifest.outputName,
      t('components.patcher.discImage')
    )
    if (handle === undefined || !claimRun(tool)) return
    try {
      const hash = await patchService.hashFile(
        file,
        track('components.patcher.checking')
      )
      const source = candidates.find((candidate) => candidate.sha256 === hash)
      if (!source) throw unsupported
      const variant = source.variants.find((candidate) =>
        Object.entries(choices).every(
          ([id, on]) => candidate.options[id] === on
        )
      )
      if (!variant) throw new MessageError('errors.noVariant')
      const data = await patchService.getData(
        entry,
        source,
        track('components.patcher.downloading', { name: source.name })
      )
      const blob = await patchService.writeTarget(
        file,
        data,
        variant,
        handle,
        track('components.patcher.writing')
      )
      if (blob) saveBlob(manifest.outputName, blob)
      setStatus({
        text: blob ? 'components.patcher.saving' : 'components.patcher.saved',
        values: { name: manifest.outputName },
        kind: 'success'
      })
    } catch (error) {
      setStatus(errorStatus(error))
    } finally {
      setProgress(null)
      releaseRun(tool)
    }
  }

  if (patches === null) {
    return (
      <div
        className="spinner"
        role="status"
        aria-label={t('pages.loading')}
      ></div>
    )
  }

  return (
    <div className="patcher">
      {patches.length === 0 && !status && (
        <p className="patch-status">{t('components.patcher.none')}</p>
      )}

      {entry && (
        <>
          <dl className="patch-facts">
            {entry.language ? (
              <>
                <dt>{t('components.patcher.language')}</dt>
                <dd>
                  {patches.length > 1 ? (
                    <select
                      value={current}
                      disabled={busy}
                      onChange={(event) =>
                        setSelected(Number(event.target.value))
                      }
                    >
                      {patches.map((patch, index) => (
                        <option key={patch.path} value={index}>
                          {patch.label}
                        </option>
                      ))}
                    </select>
                  ) : (
                    entry.label
                  )}
                  {entry.version &&
                    ` · ${t('components.patcher.versionNote', { version: entry.version })}`}
                </dd>
              </>
            ) : (
              entry.version && (
                <>
                  <dt>{t('components.patcher.version')}</dt>
                  <dd>{entry.version}</dd>
                </>
              )
            )}
            <dt>{t('components.patcher.discImage')}</dt>
            <dd>
              {t('components.patcher.discNote')}
              {manifest && (
                <ul className="patch-sources">
                  {manifest.sources.map((source) => (
                    <li key={source.sha256}>
                      {t('components.patcher.source', {
                        name: source.name,
                        size: source.size.toLocaleString(locale)
                      })}
                    </li>
                  ))}
                </ul>
              )}
            </dd>
            <dt>{t('components.patcher.download')}</dt>
            <dd>
              {t('components.patcher.downloadSize', {
                size: megabytes(entry.download, locale)
              })}
            </dd>
            <dt>{t('components.patcher.diskSpace')}</dt>
            <dd>
              {t('components.patcher.diskSpaceSize', {
                size: gigabytes(entry.outputSize, locale)
              })}
            </dd>
          </dl>

          <ul className="tool-bullets">
            <li>{t('components.patcher.browser')}</li>
            <li>{t('components.patcher.keepOpen')}</li>
          </ul>

          <DiscDrop file={file} busy={busy} onChoose={choose} />

          {manifest && manifest.options.length > 0 && (
            <fieldset className="patch-options" disabled={busy}>
              {manifest.options.map((option) => (
                <label key={option.id} className="patch-option">
                  <input
                    type="checkbox"
                    checked={choices[option.id]}
                    onChange={(event) =>
                      setPicked({
                        ...picked,
                        [option.id]: event.target.checked
                      })
                    }
                  />
                  <span>
                    <strong>
                      {KNOWN_OPTIONS.includes(option.id)
                        ? t(`${OPTIONS}.${option.id}.label`)
                        : option.id}
                    </strong>
                    {KNOWN_OPTIONS.includes(option.id) && (
                      <small>{t(`${OPTIONS}.${option.id}.note`)}</small>
                    )}
                  </span>
                </label>
              ))}
            </fieldset>
          )}

          <p className="row">
            <button
              type="button"
              className="btn accent"
              disabled={!file || !manifest || running !== null}
              onClick={create}
            >
              {t(action)}
            </button>
          </p>
          <RunElsewhere tool={tool} />
        </>
      )}

      <PatchStatus
        status={
          status?.text === UNSUPPORTED && manifest
            ? { ...status, values: { sizes: sizes(manifest.sources) } }
            : status
        }
        progress={progress}
      />
    </div>
  )
}
