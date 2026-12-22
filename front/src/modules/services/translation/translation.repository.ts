import type { ITranslationRepository, ToolPageData } from '@/types'

export default class TranslationRepository implements ITranslationRepository {
  public getTranslationData(): ToolPageData {
    return {
      title: 'pages.translation.title',
      intro: 'pages.translation.intro',
      bullets: [],
      docs: []
    }
  }
}
