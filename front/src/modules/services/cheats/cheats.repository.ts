import type { CheatCatalog, ICheatsRepository, ToolPageData } from '@/types'
import { MessageError } from '@/utils'

export default class CheatsRepository implements ICheatsRepository {
  private base = `${import.meta.env.BASE_URL}cheats/`

  public getCheatsData(): ToolPageData {
    return {
      title: 'pages.cheats.title',
      intro: 'pages.cheats.intro',
      bullets: [
        { text: 'pages.cheats.worksOn' },
        { text: 'pages.cheats.duration' }
      ],
      docs: []
    }
  }

  public async getCatalog(): Promise<CheatCatalog | null> {
    const response = await fetch(`${this.base}cheats.json`, {
      cache: 'no-store'
    })
    if (response.status === 404) return null
    if (!response.ok)
      throw new MessageError('errors.cheatList', { status: response.status })
    return response.json()
  }

  public bundleUrl(): string {
    return `${this.base}python.zip`
  }
}
