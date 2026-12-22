import type { IGlyphsRepository, ToolPageData } from '@/types'

export default class GlyphsRepository implements IGlyphsRepository {
  public getGlyphsData(): ToolPageData {
    return {
      title: 'pages.glyphs.title',
      intro: 'pages.glyphs.intro',
      bullets: [{ text: 'pages.glyphs.desktopOnly' }],
      docs: []
    }
  }
}
