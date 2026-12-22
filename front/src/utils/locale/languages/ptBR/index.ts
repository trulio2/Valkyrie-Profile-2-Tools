import type { ITranslations } from '@/types'

export const ptBR: ITranslations = {
  nav: {
    label: 'Principal',
    language: 'Idioma',
    home: 'Início',
    translation: 'Tradução',
    glyphs: 'Glifos',
    cheats: 'Trapaças',
    voices: 'Vozes',
    about: 'Sobre',
    changelog: 'Novidades',
    running: 'Um patch está em andamento nesta página'
  },
  pages: {
    documentTitle: 'Valkyrie Profile 2 - Projeto de Tradução',
    loading: 'Carregando',
    home: {
      title: 'Valkyrie Profile 2 - Tradução de Silmeria',
      subtitle: 'Projeto de tradução feito por fãs.',
      loadingImage: 'Carregando imagem',
      previousImage: 'Imagem anterior',
      nextImage: 'Próxima imagem',
      goTo: 'Ir para {name}',
      dub: 'Dublagem',
      dubNote:
        'dublagem da primeira cena gerada por síntese de voz, como prova de conceito',
      tools: 'Ferramentas',
      hints: {
        translation: 'traduza sua ISO no navegador',
        glyphs: 'texturas de glifos para o PCSX2',
        cheats: '23 trapaças para a ISO',
        voices: '85 bancos de voz'
      },
      images: {
        titleCutscene: 'Cena do título',
        firstCutscene: 'Primeira cena',
        worldMap: 'Mapa-múndi',
        npcDialog: 'Diálogo com NPC',
        inn: 'Estalagem',
        menu: 'Menu',
        characterBackground: 'História do personagem',
        systemMessage: 'Mensagem do sistema',
        finalBattle: 'Batalha final',
        him: 'Ele'
      }
    },
    translation: {
      title: 'Tradução',
      intro:
        'Escolha a imagem do seu disco e esta página cria a ISO traduzida no seu computador. Nada é instalado, e a imagem do disco nunca é enviada.',
      action: 'Criar ISO traduzida'
    },
    glyphs: {
      title: 'Texturas de glifos',
      intro:
        'Cria uma cópia do jogo que desenha cada letra como uma textura própria, para que o PCSX2 possa trocar o texto por texturas em alta resolução. O antitrapaça é desativado na mesma cópia. As ISOs traduzidas da página Tradução já podem incluir isso.',
      desktopOnly:
        'Exportar os glifos como arquivos PNG e transformar glifos editados em texturas ainda exige o programa para computador.',
      action: 'Criar ISO com texturas de glifos'
    },
    cheats: {
      title: 'Trapaças',
      intro:
        'Grava as trapaças que você escolher em uma cópia do jogo, para que funcionem sem um arquivo de trapaças do emulador. Usa o mesmo código do programa para computador, no seu navegador; a imagem do disco nunca é enviada.',
      worksOn:
        'Funciona com a versão americana, com o undub ou com uma ISO traduzida.',
      duration:
        'Algumas trapaças levam menos de um minuto; todas juntas levam cerca de três.'
    },
    voices: { title: 'Ferramenta de vozes' },
    about: {
      title: 'Sobre o projeto',
      repositories: 'Repositórios',
      publicRepository: 'Público (ferramentas + código-fonte)',
      release: 'Versões'
    },
    changelog: {
      title: 'Novidades',
      subtitle: 'Notas de versão do patch de tradução.',
      tags: { added: 'Adicionado', changed: 'Alterado', fixed: 'Corrigido' }
    },
    error: {
      title: 'Algo deu errado',
      description: 'Ocorreu um erro inesperado. Tente novamente.',
      goHome: 'Voltar ao início'
    }
  },
  components: {
    toolPage: { reference: 'Referência' },
    discDrop: { choose: 'Escolha a imagem do seu disco ou solte-a aqui' },
    runElsewhere: {
      before: 'Já há um patch em andamento na página',
      after: '. Você pode iniciar este quando ele terminar.'
    },
    patcher: {
      none: 'Nenhum patch foi publicado ainda.',
      language: 'Idioma',
      version: 'Versão',
      versionNote: 'versão {version}',
      discImage: 'Imagem do disco',
      discNote: 'Valkyrie Profile 2: Silmeria (SLUS-21452), uma destas:',
      source: '{name}, {size} bytes',
      supportedSource: '{name} ({size} bytes)',
      download: 'Download',
      downloadSize: 'até {size}',
      diskSpace: 'Espaço em disco',
      diskSpaceSize: '{size} para a nova ISO',
      browser: 'Use o Chrome ou o Edge.',
      keepOpen:
        'Verificar e gravar uma imagem de disco leva alguns minutos. Mantenha esta aba do navegador aberta até terminar; você pode visitar as outras páginas deste site.',
      options: {
        'glyph-draw': {
          label: 'Texturas de glifos',
          note: 'Desenha cada letra como uma textura própria, para que o PCSX2 possa trocar o texto por texturas em alta resolução.'
        },
        'corrupt-save': {
          label: 'Save corrompido',
          note: 'Desligado para uso no OPL; ligado mantém o código de recuperação de save corrompido e do memory card.'
        }
      },
      unsupported:
        'Este patch não é compatível com esta imagem de disco. Compatíveis: {sizes}. Uma imagem com trapaças ou outras alterações só pode ser modificada com o programa para computador.',
      checking: 'Etapa 1 de 3: verificando a imagem do disco… {percent}%',
      downloading: 'Etapa 2 de 3: baixando o patch para {name}… {percent}%',
      writing: 'Etapa 3 de 3: gravando a ISO… {percent}%',
      saving: 'Pronto. Seu navegador está salvando {name}.',
      saved: 'Pronto. {name} foi salvo e verificado.'
    },
    cheatPatcher: {
      none: 'A ferramenta de trapaças ainda não foi publicada.',
      enableAll: 'Ativar todas as trapaças',
      disableAll: 'Desativar todas as trapaças',
      locked: '{name} precisa desta opção, então ela continua ativada.',
      action: 'Criar ISO com trapaças',
      loadingPython: 'Carregando o Python no seu navegador…',
      applying: 'Aplicando {name}',
      writing: 'Gravando a ISO… {percent}%',
      saving:
        'Pronto: {count} trapaça(s) aplicada(s). Seu navegador está salvando {name}.',
      saved: 'Pronto: {count} trapaça(s) aplicada(s). {name} foi salvo.'
    }
  },
  errors: {
    patchList: 'Não foi possível carregar a lista de patches ({status}).',
    patchLoad: 'Não foi possível carregar o patch ({status}).',
    patchDownload: 'Não foi possível baixar o patch ({status}).',
    patchDamaged: 'O patch está danificado.',
    downloadDamaged:
      'Um arquivo baixado do patch está danificado. Tente novamente.',
    newerPage:
      'Este patch precisa de uma versão mais nova desta página. Recarregue-a.',
    noVariant: 'O patch não tem uma versão para estas opções.',
    mismatch:
      'A ISO finalizada não corresponde à soma de verificação esperada, então não foi salva.',
    cheatList: 'Não foi possível carregar a lista de trapaças ({status}).',
    cheatPatcher:
      'Não foi possível carregar a ferramenta de trapaças ({status}).',
    overlappingWrites:
      'A ferramenta de trapaças retornou gravações sobrepostas.'
  }
}
