import type { IHomeRepository, Image } from '@/types'

export default class HomeRepository implements IHomeRepository {
  public getDubVideo(): string {
    return 'https://github.com/user-attachments/assets/95875f89-b953-42f8-b083-fad7d9d1d7c8'
  }

  public getImageBase(): string {
    return 'https://raw.githubusercontent.com/trulio2/Valkyrie-Profile-2-Tools/refs/heads/master/images'
  }

  public getImages(): Image[] {
    return [
      { src: 'title-cutscene.png', alt: 'pages.home.images.titleCutscene' },
      { src: 'first-cutscene.png', alt: 'pages.home.images.firstCutscene' },
      { src: 'world-map.png', alt: 'pages.home.images.worldMap' },
      { src: 'npc-dialog.png', alt: 'pages.home.images.npcDialog' },
      { src: 'inn.png', alt: 'pages.home.images.inn' },
      { src: 'menu.png', alt: 'pages.home.images.menu' },
      {
        src: 'character-background.png',
        alt: 'pages.home.images.characterBackground'
      },
      { src: 'system-message.png', alt: 'pages.home.images.systemMessage' },
      { src: 'final-battle.png', alt: 'pages.home.images.finalBattle' },
      { src: 'him.png', alt: 'pages.home.images.him' }
    ]
  }

  public getProjectURL(): string {
    return 'https://github.com/trulio2/Valkyrie-Profile-2-Tools'
  }
}
