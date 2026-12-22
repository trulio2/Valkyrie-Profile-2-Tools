# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Swedish."""

#: Text written by the windows, by its English.
TEXT = {
    "HOME": "HEM",
    "TOOLS": "VERKTYG",
    "HELP": "HJÄLP",
    "Home": "Hem",
    "Translate": "Översättning",
    "Voices": "Röster",
    "Cheats": "Fusk",
    "Glyphs": "Glyfer",
    "Report a problem": "Rapportera problem",
    "Language": "Språk",
    "Version {version}": "Version {version}",
    "Version {version} · updated": "Version {version} · uppdaterad",
    "Version {version} is available": "Version {version} finns tillgänglig",
    "Version {version} is available.": "Version {version} finns tillgänglig.",
    "Get version {version}": "Hämta version {version}",
    "You have version {version}.": "Du har version {version}.",
    "You have the latest version ({version}).":
        "Du har den senaste versionen ({version}).",
    "Updated to version {version}.": "Uppdaterad till version {version}.",
    "Update not installed": "Uppdateringen installerades inte",
    "Version {version} could not be installed: {reason}\n\n"
    "Version {current} was kept.":
        "Version {version} kunde inte installeras: {reason}\n\n"
        "Version {current} finns kvar.",
    "The new version did not start: {reason}":
        "Den nya versionen startade inte: {reason}",
    "Checking…": "Söker…",
    "GitHub did not answer. Try again later.":
        "GitHub svarade inte. Försök igen senare.",
    "Could not reach GitHub. Try again later.":
        "Det gick inte att nå GitHub. Försök igen senare.",
    "Clear build cache": "Rensa byggcachen",
    "Remove the results kept from earlier builds and any downloaded build "
    "cache?\n\nThe next build computes everything again, unless it "
    "downloads the cache first.":
        "Ta bort sparade resultat från tidigare byggen och eventuell hämtad "
        "byggcache?\n\nNästa bygge beräknar allt på nytt, om det inte hämtar "
        "cachen först.",

    # Home
    "Ready": "Redo",
    "Build a translated ISO": "Skapa en översatt ISO",
    "Check for updates": "Sök efter uppdateringar",
    "{size} MB kept to speed up builds":
        "{size} MB sparat för snabbare byggen",
    "Add cheats to the ISO": "Lägg till fusk i ISO-filen",
    "Write cheats into a copy of the disc.":
        "Skriv in fusk i en kopia av skivan.",
    "Choose cheats": "Välj fusk",
    "Extract, replace, undub": "Extrahera, byt ut, undub",
    "Swap voice lines or restore the Japanese audio.":
        "Byt ut repliker eller återställ det japanska ljudet.",
    "Open voices": "Öppna röster",
    "PCSX2 Text texture replacement": "Byt texttexturer i PCSX2",
    "Turn the game's letters into HD textures.":
        "Gör om spelets bokstäver till HD-texturer.",
    "Open glyphs": "Öppna glyfer",

    # Every tool
    "Browse…": "Bläddra…",
    "Change…": "Ändra…",
    "Cancel": "Avbryt",
    "Close": "Stäng",
    "Open folder": "Öppna mapp",
    "Could not open folder": "Det gick inte att öppna mappen",
    "Show details": "Visa detaljer",
    "Hide details": "Dölj detaljer",
    "Still working": "Arbetar fortfarande",
    "A job is still running. Close anyway?":
        "Ett jobb pågår fortfarande. Stänga ändå?",
    "{time} elapsed": "{time} har gått",
    "Disc image": "Skivavbildning",
    "Disc images": "Skivavbildningar",
    "All files": "Alla filer",
    "Source": "Källa",
    "Output": "Utdata",
    "Options": "Alternativ",
    "Output folder": "Målmapp",
    "Output: {path}": "Utdata: {path}",
    "Writes {name}": "Skriver {name}",
    "Creates {path}": "Skapar {path}",
    "Overwrite?": "Skriva över?",
    "Replace?": "Ersätta?",
    "Output already exists": "Utdata finns redan",
    "Output already exists:\n{path}\n\nOverwrite?":
        "Målfilen finns redan:\n{path}\n\nSkriva över den?",
    "Output already exists:\n{path}\n\nReplace it?":
        "Målfilen finns redan:\n{path}\n\nErsätta den?",
    "{path} already holds {count} file(s) from an earlier run."
    "\n\nReplace them?":
        "{path} innehåller redan {count} fil(er) från en tidigare körning."
        "\n\nErsätta dem?",
    "File does not exist.": "Filen finns inte.",
    "Pick an ISO": "Välj en ISO",
    "Choose the USA ISO first.": "Välj USA-versionens ISO först.",
    "Unusable image": "Oanvändbar avbildning",
    "Unexpected disc image": "Oväntad skivavbildning",
    "Unsupported disc image": "Skivavbildningen stöds inte",
    "Unsupported disc image.": "Skivavbildningen stöds inte.",
    "Missing input": "Något saknas",
    "Where should the ISO be written?": "Var ska ISO-filen sparas?",
    "Where should the patched ISO be written?":
        "Var ska den patchade ISO-filen sparas?",
    "Select the USA Valkyrie Profile 2 ISO":
        "Välj USA-versionens ISO av Valkyrie Profile 2",
    "Select a USA Valkyrie Profile 2 ISO":
        "Välj en ISO av USA-versionen av Valkyrie Profile 2",
    "Select the Japanese Valkyrie Profile 2 ISO":
        "Välj den japanska ISO-filen av Valkyrie Profile 2",
    "USA source recognised ({boot}).": "USA-källa identifierad ({boot}).",
    "Japanese reference recognised ({boot}).":
        "Japansk referens identifierad ({boot}).",
    "This is {boot} ({region}), not the USA image.":
        "Det här är {boot} ({region}), inte USA-avbildningen.",
    "This is {boot} ({region}), not the Japanese image.":
        "Det här är {boot} ({region}), inte den japanska avbildningen.",
    "This is {boot} ({region}), not the supported USA image ({expected}).":
        "Det här är {boot} ({region}), inte USA-avbildningen som stöds "
        "({expected}).",
    "Enable corrupt-save": "Aktivera skadad sparfil",
    "Off for an OPL build; on keeps the corrupted-save and memory-card "
    "recovery words.":
        "Av för användning med OPL; på behåller koden som återställer "
        "skadade sparfiler och minneskort.",
    "Copying the source image… {percent}%":
        "Kopierar källavbildningen… {percent} %",
    "Patch ISO": "Patcha ISO",
    "Patch failed": "Patchningen misslyckades",
    "Patch complete in {time}.": "Patchningen blev klar på {time}.",
    "Extract failed": "Extraheringen misslyckades",
    "Extract complete in {time}.": "Extraheringen blev klar på {time}.",

    # Translation
    "Translation Builder": "Översättningsverktyg",
    "Create a translated copy of the game from the USA disc image.":
        "Skapa en översatt kopia av spelet från USA-versionens "
        "skivavbildning.",
    "Choose the USA disc image to build.":
        "Välj USA-versionens skivavbildning.",
    "A job is still running. Closing now stops it, and the unfinished file "
    "it was writing stays on disk.\n\nClose anyway?":
        "Ett jobb pågår fortfarande. Om du stänger nu avbryts det och den "
        "ofärdiga filen blir kvar på disken.\n\nStänga ändå?",
    "English": "engelska",
    "English + Japanese": "engelska + japanska",
    "Workspace ready · {rows} reference rows · {languages}":
        "Arbetsytan är redo · {rows} referensrader · {languages}",
    "Workspace not prepared · the first build reads your disc, which takes "
    "a few minutes":
        "Arbetsytan är inte förberedd · det första bygget läser skivan, "
        "vilket tar några minuter",
    "USA": "USA",
    "Japanese": "Japansk",
    "Required · a clean USA image": "Krävs · en orörd USA-avbildning",
    "Optional · adds the original script to reference tables":
        "Valfritt · lägger till originalmanuset i referenstabellerna",
    "Build settings": "Bygginställningar",
    "Download the build cache first": "Hämta byggcachen först",
    "Thorough verification": "Grundlig kontroll",
    "Reads the finished ISO back and checks every change. Slower.":
        "Läser tillbaka den färdiga ISO-filen och kontrollerar varje "
        "ändring. Långsammare.",
    "Build translated ISO": "Skapa översatt ISO",
    "Resources": "Resurser",
    "All resources": "Alla resurser",
    "Resources to build": "Resurser att bygga",
    "Type to filter · click a row to toggle it · unlisted rows keep the "
    "source disc's text":
        "Skriv för att filtrera · klicka på en rad för att växla den · "
        "övriga rader behåller källskivans text",
    "{count} of {total}": "{count} av {total}",
    "{count} of {total} selected": "{count} av {total} valda",
    "{count} shown": "{count} visas",
    "Select shown": "Markera visade",
    "Select all": "Markera alla",
    "Clear shown": "Avmarkera visade",
    "Clear all": "Avmarkera alla",
    "Use these": "Använd dessa",
    "Nothing selected": "Inget valt",
    "Choose at least one resource, or cancel to build them all.":
        "Välj minst en resurs, eller avbryt för att bygga alla.",
    "Getting the build cache…": "Hämtar byggcachen…",
    "Preparing the translation build…": "Förbereder översättningsbygget…",
    "Reading your disc for the first time…":
        "Läser skivan för första gången…",
    "Scanning disc inventory…": "Går igenom skivans innehåll…",
    "Indexing font glyphs…": "Indexerar teckensnittens glyfer…",
    "Exporting text records…": "Exporterar textposter…",
    "Arranging translator reference tables…": "Ordnar referenstabellerna…",
    "Preparing build data…": "Förbereder byggdata…",
    "Patching resource {index} of {total}":
        "Patchar resurs {index} av {total}",
    "Finishing…": "Slutför…",
    "Build failed": "Bygget misslyckades",
    "Build complete in {time}.": "Bygget blev klart på {time}.",

    # Cheats
    "Cheat Patcher": "Fusk",
    "Write chosen cheats into a copy of your disc, so they can run "
    "anywhere.":
        "Skriv in valda fusk i en kopia av skivan, så att de fungerar "
        "överallt.",
    "A patch is still running. Closing now abandons it; the unfinished "
    ".partial file is removed on the next run.\n\nClose anyway?":
        "En patchning pågår fortfarande. Om du stänger nu avbryts den; den "
        "ofärdiga .partial-filen tas bort vid nästa körning."
        "\n\nStänga ändå?",
    "A clean or patched USA image": "En orörd eller patchad USA-avbildning",
    "Enable all cheats": "Aktivera alla",
    "Disable all cheats": "Inaktivera alla",
    "{count} of {total} on": "{count} av {total} på",
    "{count} cheat(s)": "{count} fusk",
    "{cheat} needs Disable Anti-Cheat Systems, so it stays on.":
        "{cheat} kräver Stäng av fuskskyddet, så det alternativet förblir "
        "på.",
    "Writes the corrupted-save and memory-card recovery words. Turn it off "
    "for an OPL build, which is what freezes after a battle.":
        "Skriver in koden som återställer skadade sparfiler och minneskort. "
        "Stäng av den för användning med OPL, där den får spelet att frysa "
        "efter en strid.",
    "Pick a cheat": "Välj ett fusk",
    "Choose at least one cheat.": "Välj minst ett fusk.",
    "Reading the disc and rebuilding the patches…":
        "Läser skivan och bygger om patcharna…",
    "Writing the patched regions…": "Skriver de patchade delarna…",
    "Verifying every patched byte from disk…":
        "Kontrollerar varje patchad byte på disken…",
    "Patched ISO written in {time}.":
        "Den patchade ISO-filen skrevs på {time}.",

    # Glyphs
    "Glyph Tool": "Glyfverktyg",
    "Allow PCSX2 to replace the game's texts with high-resolution "
    "textures.":
        "Låt PCSX2 byta ut spelets texter mot högupplösta texturer.",
    "Patch an ISO, extract its glyphs, or turn edited glyphs into PCSX2 "
    "textures.":
        "Patcha en ISO, extrahera dess glyfer eller gör PCSX2-texturer av "
        "redigerade glyfer.",
    "A glyph operation is still running. Close anyway?":
        "Ett glyfjobb pågår fortfarande. Stänga ändå?",
    "1 · Patch ISO": "1 · Patcha ISO",
    "2 · Extract glyphs": "2 · Extrahera glyfer",
    "3 · Create DDS": "3 · Skapa DDS",
    "ISO": "ISO",
    "Patched ISO": "Patchad ISO",
    "Glyph PNGs": "Glyfer som PNG",
    "Patch an ISO": "Patcha en ISO",
    "Extract the glyphs": "Extrahera glyferna",
    "Create the textures": "Skapa texturerna",
    "Extract glyphs": "Extrahera glyfer",
    "Create DDS": "Skapa DDS",
    "Choose a clean or patched USA ISO":
        "Välj en orörd eller patchad USA-ISO",
    "Writes {name} · also turns the anti-cheat off if it is on":
        "Skriver {name} · stänger även av fuskskyddet om det är på",
    "Choose an ISO patched from the first tab · writes one "
    "glyph-<hash>.png per glyph and a sheet of them":
        "Välj en ISO som patchats på första fliken · skriver en "
        "glyph-<hash>.png per glyf och en översiktsbild",
    "Reads only glyph-<hash>.png files, square, any size · three textures "
    "per glyph":
        "Läser bara glyph-<hash>.png-filer, kvadratiska, valfri storlek · "
        "tre texturer per glyf",
    "Creates {path} · copy it into PCSX2's textures/SLUS-21452/"
    "replacements folder":
        "Skapar {path} · kopiera den till PCSX2-mappen "
        "textures/SLUS-21452/replacements",
    "Where should the glyph folder be created?":
        "Var ska glyfmappen skapas?",
    "Where should the texture folder be created?":
        "Var ska texturmappen skapas?",
    "Select the folder of glyph-<hash>.png files":
        "Välj mappen med glyph-<hash>.png-filer",
    "Select an ISO patched on the first tab":
        "Välj en ISO som patchats på första fliken",
    "Choose an ISO first.": "Välj en ISO först.",
    "Choose a patched ISO first.": "Välj en patchad ISO först.",
    "Choose an output folder first.": "Välj en målmapp först.",
    "Choose the folder of glyph PNGs first.":
        "Välj mappen med glyfernas PNG-filer först.",
    "No such folder:\n{path}": "Mappen finns inte:\n{path}",
    "Checking the ISO…": "Kontrollerar ISO-filen…",
    "Could not read the ISO.": "Det gick inte att läsa ISO-filen.",
    "Glyph textures: {glyphs} · anti-cheat: {anti_cheat}":
        "Glyftexturer: {glyphs} · fuskskydd: {anti_cheat}",
    "already on": "redan på",
    "off": "av",
    "already off": "redan av",
    "on": "på",
    "Patching the ISO…": "Patchar ISO-filen…",
    "Copying the ISO… {percent}%": "Kopierar ISO-filen… {percent} %",
    "Writing the patches…": "Skriver patcharna…",
    "Verifying the patched ISO…": "Kontrollerar den patchade ISO-filen…",
    "Extracting glyphs…": "Extraherar glyfer…",
    "Glyphs… {current}/{total}": "Glyfer… {current}/{total}",
    "Creating DDS textures…": "Skapar DDS-texturer…",
    "Create DDS failed": "Det gick inte att skapa DDS-filerna",
    "Create DDS complete in {time}.": "DDS-filerna blev klara på {time}.",

    # Voices
    "Voice Tool": "Röstverktyg",
    "Extract voice lines, put replacement WAVs back, or create a "
    "Japanese-audio ISO (more complete than the old 2011 UNDUB).":
        "Extrahera repliker, lägg in egna WAV-filer eller skapa en ISO med "
        "japanskt ljud (mer komplett än den gamla UNDUB-versionen från "
        "2011).",
    "Choose a disc image to begin.": "Välj en skivavbildning för att börja.",
    "A voice operation is still running. Close anyway?":
        "Ett röstjobb pågår fortfarande. Stänga ändå?",
    "Extract voices": "Extrahera röster",
    "Patch voices": "Byt röster",
    "Japanese audio / undub": "Japanskt ljud / undub",
    "USA (English)": "USA (engelska)",
    "Japan (Japanese)": "Japan (japanska)",
    "Europe/Australia (English)": "Europa/Australien (engelska)",
    "France": "Frankrike",
    "Germany": "Tyskland",
    "Italy": "Italien",
    "Spain": "Spanien",
    "USA (English) or Japan (Japanese)":
        "USA (engelska) eller Japan (japanska)",
    "Voice folder": "Röstmapp",
    "Creates en/ or jp/, grouped by known cutscene resource":
        "Skapar en/ eller jp/, grupperat efter kända mellansekvenser",
    "Replacement voices": "Ersättningsröster",
    "WAV folder": "WAV-mapp",
    "USA cutscene WAVs can use the larger cached USA/Japanese slot; "
    "affected banks are rebuilt automatically.":
        "WAV-filer för USA-versionens mellansekvenser kan använda det "
        "största av USA-versionens och den japanska versionens utrymmen; "
        "berörda banker byggs om automatiskt.",
    "Allow WAVs beyond available slots (trim their tails)":
        "Tillåt WAV-filer som är för långa (slutet klipps bort)",
    "V1 scope: cutscenes 0010–1389, Alicia and Lezard lines":
        "V1-omfång: mellansekvens 0010–1389, Alicias och Lezards repliker",
    "Movie WAV sync": "Synkning av filmernas WAV-ljud",
    "Seconds · negative starts earlier · TAC values round to 21.333 ms "
    "frames":
        "Sekunder · negativt börjar tidigare · TAC-värden avrundas till "
        "ramar om 21,333 ms",
    "Scene {scene}": "Scen {scene}",
    "Target and Japanese": "Mål och japansk",
    "Keeps the target release's text and creates a separate ISO. Extracted "
    "WAV files are not required.":
        "Behåller målversionens text och skapar en separat ISO. Extraherade "
        "WAV-filer behövs inte.",
    "Target ISO": "Mål-ISO",
    "USA, Europe/Australia, France, Germany, Italy or Spain":
        "USA, Europa/Australien, Frankrike, Tyskland, Italien eller Spanien",
    "Japanese ISO": "Japansk ISO",
    "The original Japanese release": "Den japanska originalversionen",
    "Extract every voice": "Extrahera alla röster",
    "Create Japanese-audio ISO": "Skapa ISO med japanskt ljud",
    "Select the USA or Japanese Valkyrie Profile 2 ISO":
        "Välj en amerikansk eller japansk ISO av Valkyrie Profile 2",
    "Select a USA or PAL Valkyrie Profile 2 ISO":
        "Välj en USA- eller PAL-ISO av Valkyrie Profile 2",
    "Select a folder of replacement WAV files":
        "Välj en mapp med ersättande WAV-filer",
    "Where should en/ or jp/ be created?": "Var ska en/ eller jp/ skapas?",
    "Where should the Japanese-audio ISO be written?":
        "Var ska ISO-filen med japanskt ljud sparas?",
    "{release} voice source recognised.": "Röstkälla identifierad: {release}.",
    "{release} target recognised.": "Mål identifierat: {release}.",
    "USA or Japanese ISO required": "En amerikansk eller japansk ISO krävs",
    "The Voice WAVs tab currently supports the USA and Japanese releases. "
    "Use PAL images on the Japanese Audio / Undub tab.":
        "WAV-flikarna stöder för närvarande USA-versionen och den japanska "
        "versionen. Använd PAL-avbildningar på fliken Japanskt ljud / undub.",
    "Use a USA or Japanese ISO for extracted WAV operations.":
        "Använd en amerikansk eller japansk ISO för att arbeta med "
        "extraherade WAV-filer.",
    "Choose the USA or Japanese ISO first.":
        "Välj den amerikanska eller japanska ISO-filen först.",
    "Target ISO required": "En mål-ISO krävs",
    "Pick a target ISO": "Välj en mål-ISO",
    "Choose a supported USA or PAL ISO first.":
        "Välj först en USA- eller PAL-ISO som stöds.",
    "Choose a supported USA or PAL Valkyrie Profile 2 ISO.":
        "Välj en USA- eller PAL-ISO av Valkyrie Profile 2 som stöds.",
    "Choose a target ISO to see the output name":
        "Välj en mål-ISO för att se filnamnet",
    "Japanese ISO required": "Den japanska ISO-filen krävs",
    "Choose the original Japanese Valkyrie Profile 2 ISO.":
        "Välj den japanska originalversionen av Valkyrie Profile 2.",
    "Move or remove this existing extraction first:\n{path}":
        "Flytta eller ta bort den befintliga extraheringen först:\n{path}",
    "Pick voice files": "Välj röstfiler",
    "Choose the folder containing replacement WAVs.":
        "Välj mappen med de ersättande WAV-filerna.",
    "Extracting every voice line…": "Extraherar alla repliker…",
    "Reading and encoding replacement voices…":
        "Läser och kodar ersättningsrösterna…",
    "Creating the Japanese-audio edition…":
        "Skapar versionen med japanskt ljud…",
    "Copying source ISO… {percent}%": "Kopierar källans ISO… {percent} %",
    "Extracting voice banks… {current}/{total}":
        "Extraherar röstbanker… {current}/{total}",
    "Repacking the complete game archive… {current}/{total}":
        "Packar om hela spelarkivet… {current}/{total}",
    "Writing replacement voices…": "Skriver ersättningsrösterna…",
    "Verifying every rebuilt resource…":
        "Kontrollerar varje ombyggd resurs…",
    "Japanese audio import failed":
        "Importen av japanskt ljud misslyckades",
    "Japanese audio import complete in {time}.":
        "Importen av japanskt ljud blev klar på {time}.",

    # Updates
    "Update available": "Uppdatering tillgänglig",
    "The tools restart to finish. Your builds and workspace are kept.":
        "Programmet startar om för att slutföra. Dina byggen och arbetsytan "
        "finns kvar.",
    "Download: {size}": "Hämtning: {size}",
    "What's new": "Nyheter",
    "Later": "Senare",
    "Update now": "Uppdatera nu",
    "Open release page": "Öppna versionssidan",
    "Starting…": "Startar…",
    "Restarting…": "Startar om…",
    "Cancelling…": "Avbryter…",
    "Downloading {done} of {total}": "Hämtar {done} av {total}",
    "Unpacking {done} of {total} files": "Packar upp {done} av {total} filer",
    "The download failed ({reason}).": "Hämtningen misslyckades ({reason}).",
    "The update stopped. {reason} Your current version is unchanged.":
        "Uppdateringen avbröts. {reason} Din nuvarande version är oförändrad.",
}

#: Finished messages from the tools, matched by their shape.
MESSAGES = {
    # Discs and files
    "no such disc image: {path}": "skivavbildningen finns inte: {path}",
    "cannot read {path}: {reason}": "det gick inte att läsa {path}: {reason}",
    "{name} does not look like a PlayStation 2 disc image: no boot "
    "executable is named in its first {size} MB":
        "{name} ser inte ut att vara en skivavbildning för PlayStation 2: "
        "ingen startfil nämns i de första {size} MB",
    "unsupported disc {boot}; select a supported Valkyrie Profile 2 USA, "
    "PAL, or Japanese release":
        "skivan {boot} stöds inte; välj en USA-, PAL- eller japansk version "
        "av Valkyrie Profile 2 som stöds",
    "source ISO does not exist: {path}": "källans ISO finns inte: {path}",
    "output must be different from the source ISO":
        "målfilen måste vara en annan än källans ISO",
    "output already exists; refusing to overwrite: {path}":
        "målfilen finns redan och skrivs inte över: {path}",
    "partial output already exists; remove it first: {path}":
        "en ofärdig målfil finns redan; ta bort den först: {path}",
    "reading and rebuilding {name}": "läser och bygger om {name}",

    # Voices
    "voice output already exists; move or remove it first: {path}":
        "röstmappen finns redan; flytta eller ta bort den först: {path}",
    "partial voice output already exists; remove it first: {path}":
        "en ofärdig röstmapp finns redan; ta bort den först: {path}",
    "voice folder does not exist: {path}": "röstmappen finns inte: {path}",
    "voice folder contains no WAV or TAC files: {path}":
        "röstmappen innehåller inga WAV- eller TAC-filer: {path}",
    "two WAV files target the same voice slot: {first} and {second}":
        "två WAV-filer gäller samma röstplats: {first} och {second}",
    "{count} WAV file(s) have no recognized voice/FMV identity: {names}":
        "{count} WAV-fil(er) kan inte kopplas till någon röst eller film: "
        "{names}",
    "cannot read WAV {path}: {reason}":
        "det gick inte att läsa WAV-filen {path}: {reason}",
    "encoded audio needs {size} bytes but its game slot holds {limit}":
        "det kodade ljudet kräver {size} byte men platsen i spelet rymmer "
        "{limit}",

    # Glyphs
    "{name} is {boot} ({region}), not the USA release ({expected})":
        "{name} är {boot} ({region}), inte USA-versionen ({expected})",
    "{name} already draws one texture per glyph and has anti-cheat off; "
    "use it as it is":
        "{name} ritar redan en textur per glyf och har fuskskyddet "
        "avstängt; använd den som den är",
    "{name} does not draw one texture per glyph; patch it first":
        "{name} ritar inte en textur per glyf; patcha den först",
    "{path} already holds {count} file(s)":
        "{path} innehåller redan {count} fil(er)",
    "{path} holds no glyph-<hash>.png files":
        "{path} innehåller inga glyph-<hash>.png-filer",
    "{name} is {width}x{height}; a glyph master must be square":
        "{name} är {width}x{height}; en glyfbild måste vara kvadratisk",

    # Build cache
    "A small download that makes the first build several times faster.":
        "En liten hämtning som gör det första bygget flera gånger snabbare.",
    "Downloaded, {size} MB.": "Hämtad, {size} MB.",
    "downloading {done} of {total} MB": "hämtar {done} av {total} MB",
    "unpacking": "packar upp",
    "already downloaded": "redan hämtad",
    "ready, {count} entries": "klar, {count} poster",
    "using the one already here ({reason})":
        "använder den som redan finns ({reason})",
    "not used ({reason}); the build computes everything itself":
        "används inte ({reason}); bygget beräknar allt själv",
    "the releases could not be read": "det gick inte att läsa utgåvorna",
    "no release has a build cache for {locale}":
        "ingen utgåva har en byggcache för {locale}",
    "there is not enough free disk space":
        "det finns inte tillräckligt med ledigt diskutrymme",
    "the download does not match its checksum":
        "hämtningen stämmer inte med kontrollsumman",

    # Updates
    "Downloading": "Hämtar",
    "Unpacking": "Packar upp",
    "Reading the checksum": "Läser kontrollsumman",
    "Starting the new version once": "Provstartar den nya versionen",
    "unknown error": "okänt fel",
    "This copy runs from source. Update it with git.":
        "Den här kopian körs från källkoden. Uppdatera den med git.",
    "This release has no package for this system. Download it from the "
    "release page.":
        "Utgåvan har inget paket för det här systemet. Hämta den från "
        "versionssidan.",
    "This release cannot be checked, so it is not installed automatically. "
    "Download it from the release page.":
        "Utgåvan kan inte kontrolleras och installeras därför inte "
        "automatiskt. Hämta den från versionssidan.",
    "This folder cannot be written to. Download the release from its page, "
    "or move the tools to a folder you own.":
        "Det går inte att skriva i den här mappen. Hämta utgåvan från dess "
        "sida eller flytta programmet till en egen mapp.",
    "The download is not from this project's releases.":
        "Hämtningen kommer inte från det här projektets utgåvor.",
    "The download did not stay on a secure connection.":
        "Hämtningen använde inte en säker anslutning hela vägen.",
    "The checksum list does not name this package.":
        "Paketet finns inte med i listan över kontrollsummor.",
    "The checksum list is too large.":
        "Listan över kontrollsummor är för stor.",
    "The update package is too large.": "Uppdateringspaketet är för stort.",
    "There is not enough free disk space.":
        "Det finns inte tillräckligt med ledigt diskutrymme.",
    "The download does not match its checksum.":
        "Hämtningen stämmer inte med kontrollsumman.",
    "The package holds an unsafe file name.":
        "Paketet innehåller ett osäkert filnamn.",
    "The package is larger than any release.":
        "Paketet är större än någon utgåva.",
    "The package holds a link.": "Paketet innehåller en länk.",
    "The package holds a link or device.":
        "Paketet innehåller en länk eller enhet.",
    "The package does not hold one application.":
        "Paketet innehåller inte exakt ett program.",
    "The package is missing application files.":
        "Programfiler saknas i paketet.",
    "The package is missing its application.": "Programmet saknas i paketet.",
    "The new copy reports version {found}, not {version}.":
        "Den nya kopian anger version {found}, inte {version}.",
    "The new copy did not start: {reason}":
        "Den nya kopian startade inte: {reason}",
    "The new copy failed its self-check.":
        "Den nya kopian klarade inte sin självkontroll.",
    "The old version did not close.": "Den gamla versionen stängdes inte.",
}

#: ``name: (title, summary)``
CHEATS = {
    "disable-anti-cheat": (
        "Stäng av fuskskyddet",
        "Stoppar kontrollen som fryser spelet efter en kodändring och hoppar "
        "över själva beräkningen, vilket också ger kortare laddningstider. "
        "Krävs av alternativen med (!) nedan."),
    "battle-anti-freeze": (
        "(!) Förhindra frysning i strid",
        "Förhindrar att spelet fryser när en karaktär från slutet av spelet "
        "är med i gruppen tidigt. Kan lämnas på; saknar betydelse efter "
        "Valhallasalen."),
    "stop-removing-characters": (
        "(!) Hindra spelet från att ta bort karaktärer",
        "Behåller skyddade gruppmedlemmar när spelet bygger om den aktiva "
        "gruppen."),
    "36-character-limit": (
        "(!) Gräns på 36 karaktärer",
        "Höjer den permanenta gränsen från 33 till 36 karaktärer."),
    "join-all-unlocked": (
        "(!) Karaktärer kommer med alla färdigheter, magier och attacker",
        "Rekryterade karaktärer har alla färdigheter, magier och attacker "
        "upplåsta från början."),
    "add-characters": (
        "(!) Lägg till karaktärer",
        "Håll in □+△+L1+L2+R1+R2 samtidigt för att lägga till "
        "specialkaraktärerna från PNACH-filen i gruppen."),
    "join-level-1": (
        "(!) Karaktärer börjar på nivå 1",
        "Karaktärer som rekryteras med Lägg till karaktärer börjar på "
        "nivå 1."),
    "heavenly-punishment-15-ap": (
        "(!) Himmelskt straff kostar 15 AP",
        "Sänker AP-kostnaden för Freyas Himmelskt straff till 15."),
    "infinite-ap-attacks": (
        "(!) Oändligt med AP och attacker",
        "Tar bort AP-kostnader och gränsen för attackkedjor i strid."),
    "battle-menu-always": (
        "(!) Stridsmenyn alltid tillgänglig",
        "Tar bort stridsmenyns väntetid så att den alltid går att öppna."),
    "dupe-attacks": (
        "(!) Dubbla attacker",
        "Gör att samma attack kan läggas på flera attackplatser."),
    "100-percent-drop-rate": (
        "(!) 100 % chans till föremål",
        "Garanterar föremål från avbrutna kroppsdelar och bossar."),
    "negate-encounters": (
        "(!) Undvik möten",
        "Ger permanent effekten av sigillstenen Den gäckande luftens lag."),
    "hold-circle-float": (
        "(!) Håll in Cirkel för att sväva",
        "Låter karaktären sväva efter ett hopp så länge Cirkel hålls in."),
    "equip-everything": (
        "Alla kan använda all utrustning",
        "Alla karaktärer kan använda alla rustningar och vapen."),
    "ether-set-effects": (
        "Effekter för Eter-utrustningen",
        "Ger passiva effekter till de fyra delarna i Eter-utrustningen."),
    "angel-slayer": (
        "Änglabane",
        "Ändrar Änglabane så att det tillåter 3 attacker."),
    "angel-slayer-passive": (
        "Passiv effekt för Änglabane",
        "Byter ut Änglabanes slumpmässiga skada mot effekten \"Kan omvandla "
        "utdelad skada till HP\"."),
    "restore-all-sealstones": (
        "Återställ en sigillsten för att låsa upp alla",
        "Låser upp alla sigillstenar när någon av dem återställs."),
    "no-limit-sealstone-withdrawals": (
        "Ingen gräns för uttag av sigillstenar",
        "Tar bort gränsen för byten; antalet kan bli negativt."),
    "99-skill-points": (
        "99 färdighetspoäng",
        "Ger varje karaktär 99 färdighetspoäng i färdighetsmenyn."),
    "all-items-99": (
        "99 av alla föremål",
        "Sätter alla vanliga föremål till 99 när föremålsmenyn öppnas."),
    "unlocked-items-99": (
        "99 av upplåsta föremål",
        "Sätter föremål du redan har till 99 när föremålsmenyn öppnas. 99 av "
        "alla föremål gäller om båda är valda."),
}
