import type { ITranslations } from '@/types'

export const svSE: ITranslations = {
  nav: {
    label: 'Huvudmeny',
    language: 'Språk',
    home: 'Hem',
    translation: 'Översättning',
    glyphs: 'Glyfer',
    cheats: 'Fusk',
    voices: 'Röster',
    about: 'Om',
    changelog: 'Ändringar',
    running: 'En patch körs på den här sidan'
  },
  pages: {
    documentTitle: 'Valkyrie Profile 2 - Översättningsprojekt',
    loading: 'Laddar',
    home: {
      title: 'Valkyrie Profile 2 - Översättning av Silmeria',
      subtitle: 'Översättningsprojekt av fans.',
      loadingImage: 'Laddar bild',
      previousImage: 'Föregående bild',
      nextImage: 'Nästa bild',
      goTo: 'Gå till {name}',
      dub: 'Dubbning',
      dubNote:
        'dubbning av den första mellansekvensen med talsyntes, som ett konceptbevis',
      tools: 'Verktyg',
      hints: {
        translation: 'översätt din ISO i webbläsaren',
        glyphs: 'glyftexturer för PCSX2',
        cheats: '23 fusk för din ISO',
        voices: '85 röstbanker'
      },
      images: {
        titleCutscene: 'Titelsekvens',
        firstCutscene: 'Första mellansekvensen',
        worldMap: 'Världskarta',
        npcDialog: 'NPC-dialog',
        inn: 'Värdshus',
        menu: 'Meny',
        characterBackground: 'Karaktärsbakgrund',
        systemMessage: 'Systemmeddelande',
        finalBattle: 'Slutstriden',
        him: 'Han'
      }
    },
    translation: {
      title: 'Översättning',
      intro:
        'Välj din skivavbildning så skapar sidan den översatta ISO-filen på din dator. Inget installeras och skivavbildningen laddas aldrig upp.',
      action: 'Skapa översatt ISO'
    },
    glyphs: {
      title: 'Glyftexturer',
      intro:
        'Skapar en kopia av spelet där varje bokstav ritas som en egen textur, så att PCSX2 kan byta ut texten mot högupplösta texturer. Fuskskyddet stängs av i samma kopia. Översatta ISO-filer från sidan Översättning kan redan innehålla detta.',
      desktopOnly:
        'För att exportera glyfer som PNG-filer och göra texturer av redigerade glyfer behövs fortfarande datorprogrammet.',
      action: 'Skapa ISO med glyftexturer'
    },
    cheats: {
      title: 'Fusk',
      intro:
        'Skriver in de fusk du väljer i en kopia av spelet, så att de fungerar utan en fuskfil i emulatorn. Samma kod som i datorprogrammet körs i din webbläsare och skivavbildningen laddas aldrig upp.',
      worksOn:
        'Fungerar med USA-versionen, undub-versionen eller en översatt ISO.',
      duration:
        'Några få fusk tar under en minut; alla fusk tillsammans tar ungefär tre.'
    },
    voices: { title: 'Röstverktyg' },
    about: {
      title: 'Om projektet',
      repositories: 'Kodförråd',
      publicRepository: 'Offentligt (verktyg + källkod)',
      release: 'Utgåvor'
    },
    changelog: {
      title: 'Ändringar',
      subtitle: 'Versionsinformation för översättningspatchen.',
      tags: { added: 'Tillagt', changed: 'Ändrat', fixed: 'Åtgärdat' }
    },
    error: {
      title: 'Något gick fel',
      description: 'Ett oväntat fel inträffade. Försök igen.',
      goHome: 'Till startsidan'
    }
  },
  components: {
    toolPage: { reference: 'Referens' },
    discDrop: { choose: 'Välj din skivavbildning eller släpp den här' },
    runElsewhere: {
      before: 'En patch körs redan på sidan',
      after: '. Du kan starta den här när den är klar.'
    },
    patcher: {
      none: 'Ingen patch har publicerats än.',
      language: 'Språk',
      version: 'Version',
      versionNote: 'version {version}',
      discImage: 'Skivavbildning',
      discNote: 'Valkyrie Profile 2: Silmeria (SLUS-21452), någon av:',
      source: '{name}, {size} byte',
      supportedSource: '{name} ({size} byte)',
      download: 'Hämtning',
      downloadSize: 'upp till {size}',
      diskSpace: 'Diskutrymme',
      diskSpaceSize: '{size} för den nya ISO-filen',
      browser: 'Använd Chrome eller Edge.',
      keepOpen:
        'Att kontrollera och skriva en skivavbildning tar några minuter. Håll den här fliken öppen tills det är klart; du kan besöka andra sidor på webbplatsen under tiden.',
      options: {
        'glyph-draw': {
          label: 'Glyftexturer',
          note: 'Ritar varje bokstav som en egen textur, så att PCSX2 kan byta ut texten mot högupplösta texturer.'
        },
        'corrupt-save': {
          label: 'Skadad sparfil',
          note: 'Av för användning med OPL; på behåller koden som återställer skadade sparfiler och minneskort.'
        }
      },
      unsupported:
        'Patchen stöder inte den här skivavbildningen. Följande stöds: {sizes}. En avbildning med fusk eller andra ändringar kan bara patchas med datorprogrammet.',
      checking: 'Steg 1 av 3: kontrollerar skivavbildningen… {percent} %',
      downloading: 'Steg 2 av 3: hämtar patchen för {name}… {percent} %',
      writing: 'Steg 3 av 3: skriver ISO-filen… {percent} %',
      saving: 'Klart. Webbläsaren sparar {name}.',
      saved: 'Klart. {name} är sparad och kontrollerad.'
    },
    cheatPatcher: {
      none: 'Fuskverktyget har inte publicerats än.',
      enableAll: 'Aktivera alla fusk',
      disableAll: 'Inaktivera alla fusk',
      locked: '{name} kräver detta, så det förblir på.',
      action: 'Skapa ISO med fusk',
      loadingPython: 'Laddar Python i webbläsaren…',
      applying: 'Lägger in {name}',
      writing: 'Skriver ISO-filen… {percent} %',
      saving: 'Klart: {count} fusk tillagda. Webbläsaren sparar {name}.',
      saved: 'Klart: {count} fusk tillagda. {name} är sparad.'
    }
  },
  errors: {
    patchList: 'Det gick inte att läsa in patchlistan ({status}).',
    patchLoad: 'Det gick inte att läsa in patchen ({status}).',
    patchDownload: 'Det gick inte att hämta patchen ({status}).',
    patchDamaged: 'Patchen är skadad.',
    downloadDamaged: 'En hämtad patchfil är skadad. Försök igen.',
    newerPage:
      'Den här patchen kräver en nyare version av sidan. Ladda om sidan.',
    noVariant: 'Patchen saknar en version för de här alternativen.',
    mismatch:
      'Den färdiga ISO-filen stämde inte med den förväntade kontrollsumman, så den sparades inte.',
    cheatList: 'Det gick inte att läsa in fusklistan ({status}).',
    cheatPatcher: 'Det gick inte att läsa in fuskverktyget ({status}).',
    overlappingWrites: 'Fuskverktyget returnerade överlappande skrivningar.'
  }
}
