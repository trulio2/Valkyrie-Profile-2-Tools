export type Locale = 'en-US' | 'pt-BR' | 'sv-SE'

export type MessageValues = Record<string, string | number>

interface INav {
  label: string
  language: string
  home: string
  translation: string
  glyphs: string
  cheats: string
  voices: string
  about: string
  changelog: string
  running: string
}

interface IPages {
  documentTitle: string
  loading: string
  home: {
    title: string
    subtitle: string
    loadingImage: string
    previousImage: string
    nextImage: string
    goTo: string
    dub: string
    dubNote: string
    tools: string
    hints: Record<'translation' | 'glyphs' | 'cheats' | 'voices', string>
    images: Record<
      | 'titleCutscene'
      | 'firstCutscene'
      | 'worldMap'
      | 'npcDialog'
      | 'inn'
      | 'menu'
      | 'characterBackground'
      | 'systemMessage'
      | 'finalBattle'
      | 'him',
      string
    >
  }
  translation: { title: string; intro: string; action: string }
  glyphs: {
    title: string
    intro: string
    desktopOnly: string
    action: string
  }
  cheats: {
    title: string
    intro: string
    worksOn: string
    duration: string
  }
  voices: { title: string }
  about: {
    title: string
    repositories: string
    publicRepository: string
    release: string
  }
  changelog: {
    title: string
    subtitle: string
    tags: Record<'added' | 'changed' | 'fixed', string>
  }
  error: { title: string; description: string; goHome: string }
}

interface IComponents {
  toolPage: { reference: string }
  discDrop: { choose: string }
  runElsewhere: { before: string; after: string }
  patcher: {
    none: string
    language: string
    version: string
    versionNote: string
    discImage: string
    discNote: string
    source: string
    supportedSource: string
    download: string
    downloadSize: string
    diskSpace: string
    diskSpaceSize: string
    browser: string
    keepOpen: string
    options: Record<
      'glyph-draw' | 'corrupt-save',
      { label: string; note: string }
    >
    unsupported: string
    checking: string
    downloading: string
    writing: string
    saving: string
    saved: string
  }
  cheatPatcher: {
    none: string
    enableAll: string
    disableAll: string
    locked: string
    action: string
    loadingPython: string
    applying: string
    writing: string
    saving: string
    saved: string
  }
}

interface IErrors {
  patchList: string
  patchLoad: string
  patchDownload: string
  patchDamaged: string
  downloadDamaged: string
  newerPage: string
  noVariant: string
  mismatch: string
  cheatList: string
  cheatPatcher: string
  overlappingWrites: string
}

export interface ITranslations {
  nav: INav
  pages: IPages
  components: IComponents
  errors: IErrors
}

export interface ILocaleService {
  getLocale(): Locale
  setLocale(newLocale: Locale): void
  getTranslation(key: string, values?: MessageValues): string
}

export interface LocaleState {
  locale: Locale
  setLocale(locale: Locale): void
}
