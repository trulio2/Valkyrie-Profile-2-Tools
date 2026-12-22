import type { AboutPageData, IAboutRepository } from '@/types'

export default class AboutRepository implements IAboutRepository {
  public getAboutData(): AboutPageData {
    return {
      intro: '',
      stats: [],
      repos: [
        {
          label: 'pages.about.publicRepository',
          href: 'https://github.com/trulio2/Valkyrie-Profile-2-Tools'
        },
        {
          label: 'pages.about.release',
          href: 'https://github.com/trulio2/Valkyrie-Profile-2-Tools/releases'
        }
      ]
    }
  }
}
