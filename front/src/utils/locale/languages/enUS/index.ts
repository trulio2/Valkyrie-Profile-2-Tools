import type { ITranslations } from '@/types'

export const enUS: ITranslations = {
  nav: {
    label: 'Primary',
    language: 'Language',
    home: 'Home',
    translation: 'Translation',
    glyphs: 'Glyphs',
    cheats: 'Cheats',
    voices: 'Voices',
    about: 'About',
    changelog: 'Changelog',
    running: 'A patch is running on this page'
  },
  pages: {
    documentTitle: 'Valkyrie Profile 2 - Translation Project',
    loading: 'Loading',
    home: {
      title: 'Valkyrie Profile 2 - Silmeria Translation',
      subtitle: 'Fan Translation Project.',
      loadingImage: 'Loading image',
      previousImage: 'Previous image',
      nextImage: 'Next image',
      goTo: 'Go to {name}',
      dub: 'Dub',
      dubNote:
        'text-to-speech generated dub for the first cutscene, as a proof of concept',
      tools: 'Tools',
      hints: {
        translation: 'translate your ISO in the browser',
        glyphs: 'glyph textures for PCSX2',
        cheats: '23 ISO cheats',
        voices: '85 voice banks'
      },
      images: {
        titleCutscene: 'Title Cutscene',
        firstCutscene: 'First Cutscene',
        worldMap: 'World Map',
        npcDialog: 'NPC Dialog',
        inn: 'Inn',
        menu: 'Menu',
        characterBackground: 'Character Background',
        systemMessage: 'System Message',
        finalBattle: 'Final Battle',
        him: 'Him'
      }
    },
    translation: {
      title: 'Translation',
      intro:
        'Choose your disc image and this page builds the translated ISO on your computer. Nothing is installed, and your disc image is never uploaded.',
      action: 'Create translated ISO'
    },
    glyphs: {
      title: 'Glyph Textures',
      intro:
        'Makes a copy of the game that draws each letter as its own texture, so PCSX2 can replace the text with high-resolution textures. The anti-cheat is turned off in the same copy. Translated ISOs from the Translation page can include this already.',
      desktopOnly:
        'Exporting glyphs as PNG files and turning edited glyphs into textures still needs the desktop tool.',
      action: 'Create glyph texture ISO'
    },
    cheats: {
      title: 'Cheats Patcher',
      intro:
        'Writes the cheats you choose into a copy of the game, so they work without an emulator cheat file. It runs the same patcher as the desktop tool, in your browser; your disc image is never uploaded.',
      worksOn: 'Works on the USA release, undub, or a translated ISO.',
      duration:
        'A few cheats take under a minute; every cheat together takes about three.'
    },
    voices: { title: 'Voices Tool' },
    about: {
      title: 'About the Project',
      repositories: 'Repositories',
      publicRepository: 'Public (tools + sources)',
      release: 'Release'
    },
    changelog: {
      title: 'Changelog',
      subtitle: 'Release notes for the translation patch.',
      tags: { added: 'Added', changed: 'Changed', fixed: 'Fixed' }
    },
    error: {
      title: 'Something went wrong',
      description: 'An unexpected error occurred. Please try again.',
      goHome: 'Go Home'
    }
  },
  components: {
    toolPage: { reference: 'Reference' },
    discDrop: { choose: 'Choose your disc image, or drop it here' },
    runElsewhere: {
      before: 'A patch is already running on the',
      after: ' page. You can start this one when it finishes.'
    },
    patcher: {
      none: 'No patch has been published yet.',
      language: 'Language',
      version: 'Version',
      versionNote: 'version {version}',
      discImage: 'Disc image',
      discNote: 'Valkyrie Profile 2: Silmeria (SLUS-21452), one of:',
      source: '{name}, {size} bytes',
      supportedSource: '{name} ({size} bytes)',
      download: 'Download',
      downloadSize: 'up to {size}',
      diskSpace: 'Disk space',
      diskSpaceSize: '{size} for the new ISO',
      browser: 'Use Chrome or Edge.',
      keepOpen:
        'Checking and writing a disc image takes a few minutes. Keep this browser tab open until it finishes; other pages of this site are fine.',
      options: {
        'glyph-draw': {
          label: 'Glyph textures',
          note: 'Draws each letter as its own texture, so PCSX2 can replace the text with high-resolution textures.'
        },
        'corrupt-save': {
          label: 'Corrupt-save',
          note: 'Off for an OPL build; on keeps the corrupted-save and memory-card recovery words.'
        }
      },
      unsupported:
        'This disc image is not one this patch supports. Supported: {sizes}. An image with cheats or other changes can only be patched with the desktop tool.',
      checking: 'Step 1 of 3: checking your disc image… {percent}%',
      downloading: 'Step 2 of 3: downloading the patch for {name}… {percent}%',
      writing: 'Step 3 of 3: writing the ISO… {percent}%',
      saving: 'Done. Your browser is saving {name}.',
      saved: 'Done. {name} is saved and verified.'
    },
    cheatPatcher: {
      none: 'The cheat patcher has not been published yet.',
      enableAll: 'Enable all cheats',
      disableAll: 'Disable all cheats',
      locked: '{name} needs it, so it stays on.',
      action: 'Create ISO with cheats',
      loadingPython: 'Loading Python in your browser…',
      applying: 'Applying {name}',
      writing: 'Writing the ISO… {percent}%',
      saving: 'Done: {count} cheat(s) applied. Your browser is saving {name}.',
      saved: 'Done: {count} cheat(s) applied. {name} is saved.'
    }
  },
  errors: {
    patchList: 'Could not load the patch list ({status}).',
    patchLoad: 'Could not load the patch ({status}).',
    patchDownload: 'Could not download the patch ({status}).',
    patchDamaged: 'The patch is damaged.',
    downloadDamaged: 'A downloaded patch file is damaged. Try again.',
    newerPage: 'This patch needs a newer version of this page. Reload it.',
    noVariant: 'The patch has no build for these options.',
    mismatch:
      'The finished ISO did not match the expected checksum, so it was not saved.',
    cheatList: 'Could not load the cheat list ({status}).',
    cheatPatcher: 'Could not load the cheat patcher ({status}).',
    overlappingWrites: 'The cheat patcher returned overlapping writes.'
  }
}
