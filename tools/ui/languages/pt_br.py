# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Brazilian Portuguese."""

#: Text written by the windows, by its English.
TEXT = {
    "HOME": "INÍCIO",
    "TOOLS": "FERRAMENTAS",
    "HELP": "AJUDA",
    "Home": "Início",
    "Translate": "Tradução",
    "Voices": "Vozes",
    "Cheats": "Trapaças",
    "Glyphs": "Glifos",
    "Report a problem": "Relatar um problema",
    "Language": "Idioma",
    "Version {version}": "Versão {version}",
    "Version {version} · updated": "Versão {version} · atualizada",
    "Version {version} is available": "A versão {version} está disponível",
    "Version {version} is available.": "A versão {version} está disponível.",
    "Get version {version}": "Obter a versão {version}",
    "You have version {version}.": "Você tem a versão {version}.",
    "You have the latest version ({version}).":
        "Você tem a versão mais recente ({version}).",
    "Updated to version {version}.": "Atualizado para a versão {version}.",
    "Update not installed": "Atualização não instalada",
    "Version {version} could not be installed: {reason}\n\n"
    "Version {current} was kept.":
        "Não foi possível instalar a versão {version}: {reason}\n\n"
        "A versão {current} foi mantida.",
    "The new version did not start: {reason}":
        "A nova versão não iniciou: {reason}",
    "Checking…": "Verificando…",
    "GitHub did not answer. Try again later.":
        "O GitHub não respondeu. Tente de novo mais tarde.",
    "Could not reach GitHub. Try again later.":
        "Não foi possível acessar o GitHub. Tente de novo mais tarde.",
    "Clear build cache": "Limpar o cache de criação",
    "Remove the results kept from earlier builds and any downloaded build "
    "cache?\n\nThe next build computes everything again, unless it "
    "downloads the cache first.":
        "Remover os resultados guardados de criações anteriores e o cache "
        "de criação baixado?\n\nA próxima criação calculará tudo de novo, "
        "a menos que baixe o cache antes.",

    # Home
    "Ready": "Pronto",
    "Build a translated ISO": "Criar uma ISO traduzida",
    "Check for updates": "Verificar atualizações",
    "{size} MB kept to speed up builds":
        "{size} MB guardados para agilizar as criações",
    "Add cheats to the ISO": "Adicione trapaças à ISO",
    "Write cheats into a copy of the disc.":
        "Grave trapaças em uma cópia do disco.",
    "Choose cheats": "Escolher trapaças",
    "Extract, replace, undub": "Extrair, trocar, undub",
    "Swap voice lines or restore the Japanese audio.":
        "Troque as falas ou restaure o áudio japonês.",
    "Open voices": "Abrir vozes",
    "PCSX2 Text texture replacement": "Texturas HD no PCSX2",
    "Turn the game's letters into HD textures.":
        "Transforme as letras do jogo em texturas HD.",
    "Open glyphs": "Abrir glifos",

    # Every tool
    "Browse…": "Procurar…",
    "Change…": "Alterar…",
    "Cancel": "Cancelar",
    "Close": "Fechar",
    "Open folder": "Abrir pasta",
    "Could not open folder": "Não foi possível abrir a pasta",
    "Show details": "Mostrar detalhes",
    "Hide details": "Ocultar detalhes",
    "Still working": "Ainda em andamento",
    "A job is still running. Close anyway?":
        "Uma tarefa ainda está em andamento. Fechar mesmo assim?",
    "{time} elapsed": "{time} decorridos",
    "Disc image": "Imagem do disco",
    "Disc images": "Imagens de disco",
    "All files": "Todos os arquivos",
    "Source": "Origem",
    "Output": "Saída",
    "Options": "Opções",
    "Output folder": "Pasta de saída",
    "Output: {path}": "Saída: {path}",
    "Writes {name}": "Grava {name}",
    "Creates {path}": "Cria {path}",
    "Overwrite?": "Substituir?",
    "Replace?": "Substituir?",
    "Output already exists": "A saída já existe",
    "Output already exists:\n{path}\n\nOverwrite?":
        "O arquivo de saída já existe:\n{path}\n\nSobrescrever?",
    "Output already exists:\n{path}\n\nReplace it?":
        "O arquivo de saída já existe:\n{path}\n\nSubstituir?",
    "{path} already holds {count} file(s) from an earlier run."
    "\n\nReplace them?":
        "{path} já contém {count} arquivo(s) de uma execução anterior."
        "\n\nSubstituir?",
    "File does not exist.": "O arquivo não existe.",
    "Pick an ISO": "Escolha uma ISO",
    "Choose the USA ISO first.": "Escolha primeiro a ISO americana.",
    "Unusable image": "Imagem inutilizável",
    "Unexpected disc image": "Imagem de disco inesperada",
    "Unsupported disc image": "Imagem de disco não compatível",
    "Unsupported disc image.": "Imagem de disco não compatível.",
    "Missing input": "Falta uma informação",
    "Where should the ISO be written?": "Onde a ISO deve ser gravada?",
    "Where should the patched ISO be written?":
        "Onde a ISO modificada deve ser gravada?",
    "Select the USA Valkyrie Profile 2 ISO":
        "Selecione a ISO americana de Valkyrie Profile 2",
    "Select a USA Valkyrie Profile 2 ISO":
        "Selecione uma ISO americana de Valkyrie Profile 2",
    "Select the Japanese Valkyrie Profile 2 ISO":
        "Selecione a ISO japonesa de Valkyrie Profile 2",
    "USA source recognised ({boot}).": "Origem americana reconhecida ({boot}).",
    "Japanese reference recognised ({boot}).":
        "Referência japonesa reconhecida ({boot}).",
    "This is {boot} ({region}), not the USA image.":
        "Este disco é {boot} ({region}), não a imagem americana.",
    "This is {boot} ({region}), not the Japanese image.":
        "Este disco é {boot} ({region}), não a imagem japonesa.",
    "This is {boot} ({region}), not the supported USA image ({expected}).":
        "Este disco é {boot} ({region}), não a imagem americana compatível "
        "({expected}).",
    "Enable corrupt-save": "Ativar save corrompido",
    "Off for an OPL build; on keeps the corrupted-save and memory-card "
    "recovery words.":
        "Desligado para uso no OPL; ligado mantém o código de recuperação "
        "de save corrompido e do memory card.",
    "Copying the source image… {percent}%":
        "Copiando a imagem de origem… {percent}%",
    "Patch ISO": "Modificar ISO",
    "Patch failed": "A modificação falhou",
    "Patch complete in {time}.": "Modificação concluída em {time}.",
    "Extract failed": "A extração falhou",
    "Extract complete in {time}.": "Extração concluída em {time}.",

    # Translation
    "Translation Builder": "Gerador de tradução",
    "Create a translated copy of the game from the USA disc image.":
        "Crie uma cópia traduzida do jogo a partir da imagem do disco "
        "americano.",
    "Choose the USA disc image to build.":
        "Escolha a imagem do disco americano para criar a ISO.",
    "A job is still running. Closing now stops it, and the unfinished file "
    "it was writing stays on disk.\n\nClose anyway?":
        "Uma tarefa ainda está em andamento. Fechar agora a interrompe, e o "
        "arquivo incompleto que ela gravava continua no disco."
        "\n\nFechar mesmo assim?",
    "English": "inglês",
    "English + Japanese": "inglês + japonês",
    "Workspace ready · {rows} reference rows · {languages}":
        "Área de trabalho pronta · {rows} linhas de referência · {languages}",
    "Workspace not prepared · the first build reads your disc, which takes "
    "a few minutes":
        "Área de trabalho não preparada · a primeira criação lê o seu disco, "
        "o que leva alguns minutos",
    "USA": "Americana",
    "Japanese": "Japonesa",
    "Required · a clean USA image":
        "Obrigatória · uma imagem americana original",
    "Optional · adds the original script to reference tables":
        "Opcional · adiciona o texto original às tabelas de referência",
    "Build settings": "Configurações de criação",
    "Download the build cache first": "Baixar antes o cache de criação",
    "Thorough verification": "Verificação completa",
    "Reads the finished ISO back and checks every change. Slower.":
        "Relê a ISO finalizada e confere cada alteração. Mais lento.",
    "Build translated ISO": "Criar ISO traduzida",
    "Resources": "Recursos",
    "All resources": "Todos os recursos",
    "Resources to build": "Recursos a criar",
    "Type to filter · click a row to toggle it · unlisted rows keep the "
    "source disc's text":
        "Digite para filtrar · clique em uma linha para marcá-la · as "
        "linhas de fora mantêm o texto do disco de origem",
    "{count} of {total}": "{count} de {total}",
    "{count} of {total} selected": "{count} de {total} selecionados",
    "{count} shown": "{count} visíveis",
    "Select shown": "Marcar visíveis",
    "Select all": "Marcar todos",
    "Clear shown": "Desmarcar visíveis",
    "Clear all": "Desmarcar todos",
    "Use these": "Usar estes",
    "Nothing selected": "Nada selecionado",
    "Choose at least one resource, or cancel to build them all.":
        "Escolha pelo menos um recurso ou cancele para criar todos.",
    "Getting the build cache…": "Obtendo o cache de criação…",
    "Preparing the translation build…": "Preparando a criação da tradução…",
    "Reading your disc for the first time…":
        "Lendo o seu disco pela primeira vez…",
    "Scanning disc inventory…": "Examinando o conteúdo do disco…",
    "Indexing font glyphs…": "Indexando os glifos das fontes…",
    "Exporting text records…": "Exportando os registros de texto…",
    "Arranging translator reference tables…":
        "Organizando as tabelas de referência…",
    "Preparing build data…": "Preparando os dados de criação…",
    "Patching resource {index} of {total}":
        "Modificando o recurso {index} de {total}",
    "Finishing…": "Finalizando…",
    "Build failed": "A criação falhou",
    "Build complete in {time}.": "Criação concluída em {time}.",

    # Cheats
    "Cheat Patcher": "Trapaças",
    "Write chosen cheats into a copy of your disc, so they can run "
    "anywhere.":
        "Grave as trapaças escolhidas em uma cópia do seu disco, para que "
        "funcionem em qualquer lugar.",
    "A patch is still running. Closing now abandons it; the unfinished "
    ".partial file is removed on the next run.\n\nClose anyway?":
        "Uma modificação ainda está em andamento. Fechar agora a abandona; "
        "o arquivo .partial incompleto é removido na próxima execução."
        "\n\nFechar mesmo assim?",
    "A clean or patched USA image":
        "Uma imagem americana original ou modificada",
    "Enable all cheats": "Ativar todas",
    "Disable all cheats": "Desativar todas",
    "{count} of {total} on": "{count} de {total} ativadas",
    "{count} cheat(s)": "{count} trapaça(s)",
    "{cheat} needs Disable Anti-Cheat Systems, so it stays on.":
        "{cheat} precisa de Desativar o antitrapaça, então essa opção "
        "continua ativada.",
    "Writes the corrupted-save and memory-card recovery words. Turn it off "
    "for an OPL build, which is what freezes after a battle.":
        "Grava o código de recuperação de save corrompido e do memory card. "
        "Desligue para uso no OPL, que é o que trava depois de uma batalha.",
    "Pick a cheat": "Escolha uma trapaça",
    "Choose at least one cheat.": "Escolha pelo menos uma trapaça.",
    "Reading the disc and rebuilding the patches…":
        "Lendo o disco e refazendo as modificações…",
    "Writing the patched regions…": "Gravando as regiões modificadas…",
    "Verifying every patched byte from disk…":
        "Verificando no disco cada byte modificado…",
    "Patched ISO written in {time}.": "ISO modificada gravada em {time}.",

    # Glyphs
    "Glyph Tool": "Ferramenta de glifos",
    "Allow PCSX2 to replace the game's texts with high-resolution "
    "textures.":
        "Permita que o PCSX2 troque os textos do jogo por texturas em alta "
        "resolução.",
    "Patch an ISO, extract its glyphs, or turn edited glyphs into PCSX2 "
    "textures.":
        "Modifique uma ISO, extraia seus glifos ou transforme glifos "
        "editados em texturas do PCSX2.",
    "A glyph operation is still running. Close anyway?":
        "Uma operação com glifos ainda está em andamento. Fechar mesmo "
        "assim?",
    "1 · Patch ISO": "1 · Modificar ISO",
    "2 · Extract glyphs": "2 · Extrair glifos",
    "3 · Create DDS": "3 · Criar DDS",
    "ISO": "ISO",
    "Patched ISO": "ISO modificada",
    "Glyph PNGs": "PNGs dos glifos",
    "Patch an ISO": "Modificar uma ISO",
    "Extract the glyphs": "Extrair os glifos",
    "Create the textures": "Criar as texturas",
    "Extract glyphs": "Extrair glifos",
    "Create DDS": "Criar DDS",
    "Choose a clean or patched USA ISO":
        "Escolha uma ISO americana original ou modificada",
    "Writes {name} · also turns the anti-cheat off if it is on":
        "Grava {name} · também desativa o antitrapaça, se estiver ativo",
    "Choose an ISO patched from the first tab · writes one "
    "glyph-<hash>.png per glyph and a sheet of them":
        "Escolha uma ISO modificada na primeira aba · grava um "
        "glyph-<hash>.png por glifo e uma folha com todos",
    "Reads only glyph-<hash>.png files, square, any size · three textures "
    "per glyph":
        "Lê apenas arquivos glyph-<hash>.png, quadrados, de qualquer "
        "tamanho · três texturas por glifo",
    "Creates {path} · copy it into PCSX2's textures/SLUS-21452/"
    "replacements folder":
        "Cria {path} · copie para a pasta textures/SLUS-21452/replacements "
        "do PCSX2",
    "Where should the glyph folder be created?":
        "Onde a pasta de glifos deve ser criada?",
    "Where should the texture folder be created?":
        "Onde a pasta de texturas deve ser criada?",
    "Select the folder of glyph-<hash>.png files":
        "Selecione a pasta com os arquivos glyph-<hash>.png",
    "Select an ISO patched on the first tab":
        "Selecione uma ISO modificada na primeira aba",
    "Choose an ISO first.": "Escolha primeiro uma ISO.",
    "Choose a patched ISO first.": "Escolha primeiro uma ISO modificada.",
    "Choose an output folder first.": "Escolha primeiro uma pasta de saída.",
    "Choose the folder of glyph PNGs first.":
        "Escolha primeiro a pasta com os PNGs dos glifos.",
    "No such folder:\n{path}": "Esta pasta não existe:\n{path}",
    "Checking the ISO…": "Verificando a ISO…",
    "Could not read the ISO.": "Não foi possível ler a ISO.",
    "Glyph textures: {glyphs} · anti-cheat: {anti_cheat}":
        "Texturas de glifos: {glyphs} · antitrapaça: {anti_cheat}",
    "already on": "já ativadas",
    "off": "desativadas",
    "already off": "já desativado",
    "on": "ativo",
    "Patching the ISO…": "Modificando a ISO…",
    "Copying the ISO… {percent}%": "Copiando a ISO… {percent}%",
    "Writing the patches…": "Gravando as modificações…",
    "Verifying the patched ISO…": "Verificando a ISO modificada…",
    "Extracting glyphs…": "Extraindo os glifos…",
    "Glyphs… {current}/{total}": "Glifos… {current}/{total}",
    "Creating DDS textures…": "Criando as texturas DDS…",
    "Create DDS failed": "A criação das DDS falhou",
    "Create DDS complete in {time}.": "Criação das DDS concluída em {time}.",

    # Voices
    "Voice Tool": "Ferramenta de vozes",
    "Extract voice lines, put replacement WAVs back, or create a "
    "Japanese-audio ISO (more complete than the old 2011 UNDUB).":
        "Extraia as falas, coloque WAVs substitutos ou crie uma ISO com "
        "áudio japonês (mais completa que o antigo UNDUB de 2011).",
    "Choose a disc image to begin.":
        "Escolha uma imagem de disco para começar.",
    "A voice operation is still running. Close anyway?":
        "Uma operação com vozes ainda está em andamento. Fechar mesmo assim?",
    "Extract voices": "Extrair vozes",
    "Patch voices": "Trocar vozes",
    "Japanese audio / undub": "Áudio japonês / undub",
    "USA (English)": "EUA (inglês)",
    "Japan (Japanese)": "Japão (japonês)",
    "Europe/Australia (English)": "Europa/Austrália (inglês)",
    "France": "França",
    "Germany": "Alemanha",
    "Italy": "Itália",
    "Spain": "Espanha",
    "USA (English) or Japan (Japanese)": "EUA (inglês) ou Japão (japonês)",
    "Voice folder": "Pasta das vozes",
    "Creates en/ or jp/, grouped by known cutscene resource":
        "Cria en/ ou jp/, agrupadas por recurso de cena conhecido",
    "Replacement voices": "Vozes substitutas",
    "WAV folder": "Pasta dos WAVs",
    "USA cutscene WAVs can use the larger cached USA/Japanese slot; "
    "affected banks are rebuilt automatically.":
        "Os WAVs de cenas americanas podem usar o maior espaço entre o "
        "americano e o japonês; os bancos afetados são refeitos "
        "automaticamente.",
    "Allow WAVs beyond available slots (trim their tails)":
        "Permitir WAVs maiores que o espaço disponível (corta o final)",
    "V1 scope: cutscenes 0010–1389, Alicia and Lezard lines":
        "Escopo V1: cenas 0010–1389, falas de Alicia e Lezard",
    "Movie WAV sync": "Sincronia dos WAVs dos vídeos",
    "Seconds · negative starts earlier · TAC values round to 21.333 ms "
    "frames":
        "Segundos · negativo começa antes · valores TAC são arredondados "
        "para quadros de 21,333 ms",
    "Scene {scene}": "Cena {scene}",
    "Target and Japanese": "Destino e japonesa",
    "Keeps the target release's text and creates a separate ISO. Extracted "
    "WAV files are not required.":
        "Mantém o texto da versão de destino e cria uma ISO separada. Os "
        "WAVs extraídos não são necessários.",
    "Target ISO": "ISO de destino",
    "USA, Europe/Australia, France, Germany, Italy or Spain":
        "EUA, Europa/Austrália, França, Alemanha, Itália ou Espanha",
    "Japanese ISO": "ISO japonesa",
    "The original Japanese release": "A versão japonesa original",
    "Extract every voice": "Extrair todas as vozes",
    "Create Japanese-audio ISO": "Criar ISO com áudio japonês",
    "Select the USA or Japanese Valkyrie Profile 2 ISO":
        "Selecione a ISO americana ou japonesa de Valkyrie Profile 2",
    "Select a USA or PAL Valkyrie Profile 2 ISO":
        "Selecione uma ISO americana ou PAL de Valkyrie Profile 2",
    "Select a folder of replacement WAV files":
        "Selecione uma pasta com os WAVs substitutos",
    "Where should en/ or jp/ be created?": "Onde criar en/ ou jp/?",
    "Where should the Japanese-audio ISO be written?":
        "Onde a ISO com áudio japonês deve ser gravada?",
    "{release} voice source recognised.":
        "Origem de vozes reconhecida: {release}.",
    "{release} target recognised.": "Destino reconhecido: {release}.",
    "USA or Japanese ISO required": "É necessária uma ISO americana ou japonesa",
    "The Voice WAVs tab currently supports the USA and Japanese releases. "
    "Use PAL images on the Japanese Audio / Undub tab.":
        "As abas de WAVs aceitam por enquanto as versões americana e "
        "japonesa. Use imagens PAL na aba Áudio japonês / undub.",
    "Use a USA or Japanese ISO for extracted WAV operations.":
        "Use uma ISO americana ou japonesa para trabalhar com WAVs extraídos.",
    "Choose the USA or Japanese ISO first.":
        "Escolha primeiro a ISO americana ou japonesa.",
    "Target ISO required": "É necessária uma ISO de destino",
    "Pick a target ISO": "Escolha uma ISO de destino",
    "Choose a supported USA or PAL ISO first.":
        "Escolha primeiro uma ISO americana ou PAL compatível.",
    "Choose a supported USA or PAL Valkyrie Profile 2 ISO.":
        "Escolha uma ISO americana ou PAL compatível de Valkyrie Profile 2.",
    "Choose a target ISO to see the output name":
        "Escolha uma ISO de destino para ver o nome do arquivo de saída",
    "Japanese ISO required": "É necessária a ISO japonesa",
    "Choose the original Japanese Valkyrie Profile 2 ISO.":
        "Escolha a ISO japonesa original de Valkyrie Profile 2.",
    "Move or remove this existing extraction first:\n{path}":
        "Mova ou remova primeiro esta extração existente:\n{path}",
    "Pick voice files": "Escolha os arquivos de voz",
    "Choose the folder containing replacement WAVs.":
        "Escolha a pasta que contém os WAVs substitutos.",
    "Extracting every voice line…": "Extraindo todas as falas…",
    "Reading and encoding replacement voices…":
        "Lendo e codificando as vozes substitutas…",
    "Creating the Japanese-audio edition…":
        "Criando a edição com áudio japonês…",
    "Copying source ISO… {percent}%": "Copiando a ISO de origem… {percent}%",
    "Extracting voice banks… {current}/{total}":
        "Extraindo os bancos de voz… {current}/{total}",
    "Repacking the complete game archive… {current}/{total}":
        "Reempacotando todos os arquivos do jogo… {current}/{total}",
    "Writing replacement voices…": "Gravando as vozes substitutas…",
    "Verifying every rebuilt resource…": "Verificando cada recurso refeito…",
    "Japanese audio import failed": "A importação do áudio japonês falhou",
    "Japanese audio import complete in {time}.":
        "Importação do áudio japonês concluída em {time}.",

    # Updates
    "Update available": "Atualização disponível",
    "The tools restart to finish. Your builds and workspace are kept.":
        "O programa reinicia para concluir. Suas criações e a área de "
        "trabalho são mantidas.",
    "Download: {size}": "Download: {size}",
    "What's new": "Novidades",
    "Later": "Mais tarde",
    "Update now": "Atualizar agora",
    "Open release page": "Abrir a página da versão",
    "Starting…": "Iniciando…",
    "Restarting…": "Reiniciando…",
    "Cancelling…": "Cancelando…",
    "Downloading {done} of {total}": "Baixando {done} de {total}",
    "Unpacking {done} of {total} files":
        "Descompactando {done} de {total} arquivos",
    "The download failed ({reason}).": "O download falhou ({reason}).",
    "The update stopped. {reason} Your current version is unchanged.":
        "A atualização parou. {reason} Sua versão atual não foi alterada.",
}

#: Finished messages from the tools, matched by their shape.
MESSAGES = {
    # Discs and files
    "no such disc image: {path}": "esta imagem de disco não existe: {path}",
    "cannot read {path}: {reason}": "não foi possível ler {path}: {reason}",
    "{name} does not look like a PlayStation 2 disc image: no boot "
    "executable is named in its first {size} MB":
        "{name} não parece ser uma imagem de disco de PlayStation 2: nenhum "
        "executável de inicialização aparece nos primeiros {size} MB",
    "unsupported disc {boot}; select a supported Valkyrie Profile 2 USA, "
    "PAL, or Japanese release":
        "disco não compatível: {boot}; selecione uma versão americana, PAL "
        "ou japonesa compatível de Valkyrie Profile 2",
    "source ISO does not exist: {path}": "a ISO de origem não existe: {path}",
    "output must be different from the source ISO":
        "a saída precisa ser diferente da ISO de origem",
    "output already exists; refusing to overwrite: {path}":
        "a saída já existe e não será sobrescrita: {path}",
    "partial output already exists; remove it first: {path}":
        "já existe uma saída incompleta; remova-a primeiro: {path}",
    "reading and rebuilding {name}": "lendo e refazendo {name}",

    # Voices
    "voice output already exists; move or remove it first: {path}":
        "a saída de vozes já existe; mova-a ou remova-a primeiro: {path}",
    "partial voice output already exists; remove it first: {path}":
        "já existe uma saída de vozes incompleta; remova-a primeiro: {path}",
    "voice folder does not exist: {path}":
        "a pasta de vozes não existe: {path}",
    "voice folder contains no WAV or TAC files: {path}":
        "a pasta de vozes não contém arquivos WAV ou TAC: {path}",
    "two WAV files target the same voice slot: {first} and {second}":
        "dois arquivos WAV usam o mesmo espaço de voz: {first} e {second}",
    "{count} WAV file(s) have no recognized voice/FMV identity: {names}":
        "{count} arquivo(s) WAV sem identificação de voz ou vídeo "
        "reconhecida: {names}",
    "cannot read WAV {path}: {reason}":
        "não foi possível ler o WAV {path}: {reason}",
    "encoded audio needs {size} bytes but its game slot holds {limit}":
        "o áudio codificado precisa de {size} bytes, mas o espaço dele no "
        "jogo comporta {limit}",

    # Glyphs
    "{name} is {boot} ({region}), not the USA release ({expected})":
        "{name} é {boot} ({region}), não a versão americana ({expected})",
    "{name} already draws one texture per glyph and has anti-cheat off; "
    "use it as it is":
        "{name} já desenha uma textura por glifo e está com o antitrapaça "
        "desativado; use-a como está",
    "{name} does not draw one texture per glyph; patch it first":
        "{name} não desenha uma textura por glifo; modifique-a primeiro",
    "{path} already holds {count} file(s)":
        "{path} já contém {count} arquivo(s)",
    "{path} holds no glyph-<hash>.png files":
        "{path} não contém arquivos glyph-<hash>.png",
    "{name} is {width}x{height}; a glyph master must be square":
        "{name} tem {width}x{height}; a imagem de um glifo precisa ser "
        "quadrada",

    # Build cache
    "A small download that makes the first build several times faster.":
        "Um download pequeno que deixa a primeira criação várias vezes mais "
        "rápida.",
    "Downloaded, {size} MB.": "Baixado, {size} MB.",
    "downloading {done} of {total} MB": "baixando {done} de {total} MB",
    "unpacking": "descompactando",
    "already downloaded": "já baixado",
    "ready, {count} entries": "pronto, {count} itens",
    "using the one already here ({reason})": "usando o que já existe ({reason})",
    "not used ({reason}); the build computes everything itself":
        "não usado ({reason}); a criação calcula tudo por conta própria",
    "the releases could not be read": "não foi possível ler as versões",
    "no release has a build cache for {locale}":
        "nenhuma versão tem um cache de criação para {locale}",
    "there is not enough free disk space": "não há espaço livre suficiente",
    "the download does not match its checksum":
        "o download não corresponde à soma de verificação",

    # Updates
    "Downloading": "Baixando",
    "Unpacking": "Descompactando",
    "Reading the checksum": "Lendo a soma de verificação",
    "Starting the new version once": "Iniciando a nova versão uma vez",
    "unknown error": "erro desconhecido",
    "This copy runs from source. Update it with git.":
        "Esta cópia roda a partir do código-fonte. Atualize-a com o git.",
    "This release has no package for this system. Download it from the "
    "release page.":
        "Esta versão não tem um pacote para este sistema. Baixe-a na página "
        "da versão.",
    "This release cannot be checked, so it is not installed automatically. "
    "Download it from the release page.":
        "Não é possível verificar esta versão, então ela não é instalada "
        "automaticamente. Baixe-a na página da versão.",
    "This folder cannot be written to. Download the release from its page, "
    "or move the tools to a folder you own.":
        "Não é possível gravar nesta pasta. Baixe a versão na página dela ou "
        "mova o programa para uma pasta sua.",
    "The download is not from this project's releases.":
        "O download não vem das versões deste projeto.",
    "The download did not stay on a secure connection.":
        "O download não permaneceu em uma conexão segura.",
    "The checksum list does not name this package.":
        "A lista de somas de verificação não inclui este pacote.",
    "The checksum list is too large.":
        "A lista de somas de verificação é grande demais.",
    "The update package is too large.":
        "O pacote de atualização é grande demais.",
    "There is not enough free disk space.":
        "Não há espaço livre suficiente no disco.",
    "The download does not match its checksum.":
        "O download não corresponde à soma de verificação.",
    "The package holds an unsafe file name.":
        "O pacote contém um nome de arquivo inseguro.",
    "The package is larger than any release.":
        "O pacote é maior que qualquer versão.",
    "The package holds a link.": "O pacote contém um link.",
    "The package holds a link or device.":
        "O pacote contém um link ou dispositivo.",
    "The package does not hold one application.":
        "O pacote não contém um único programa.",
    "The package is missing application files.":
        "Faltam arquivos do programa no pacote.",
    "The package is missing its application.": "Falta o programa no pacote.",
    "The new copy reports version {found}, not {version}.":
        "A nova cópia informa a versão {found}, não {version}.",
    "The new copy did not start: {reason}":
        "A nova cópia não iniciou: {reason}",
    "The new copy failed its self-check.":
        "A nova cópia falhou na autoverificação.",
    "The old version did not close.": "A versão antiga não fechou.",
}

#: ``name: (title, summary)``
CHEATS = {
    "disable-anti-cheat": (
        "Desativar o antitrapaça",
        "Impede a verificação que trava o jogo depois de qualquer alteração "
        "no código e pula o próprio cálculo, o que também encurta os "
        "carregamentos. Exigido pelas opções com (!) abaixo."),
    "battle-anti-freeze": (
        "(!) Evitar travamento nas batalhas",
        "Evita o travamento quando um personagem do fim do jogo entra cedo "
        "no grupo ativo. Pode ficar ligado; deixa de importar depois do "
        "Salão de Valhalla."),
    "stop-removing-characters": (
        "(!) Impedir que o jogo remova personagens",
        "Mantém os membros protegidos do grupo quando o jogo refaz a "
        "formação ativa."),
    "36-character-limit": (
        "(!) Limite de 36 personagens",
        "Aumenta o limite permanente de 33 para 36 personagens."),
    "join-all-unlocked": (
        "(!) Personagens entram com todas as habilidades, magias e ataques",
        "Os personagens recrutados chegam com todas as habilidades, magias e "
        "ataques desbloqueados."),
    "add-characters": (
        "(!) Adicionar personagens",
        "Segure □+△+L1+L2+R1+R2 juntos para adicionar ao grupo os "
        "personagens especiais do PNACH."),
    "join-level-1": (
        "(!) Personagens entram no nível 1",
        "Os personagens recrutados por Adicionar personagens entram no "
        "nível 1."),
    "heavenly-punishment-15-ap": (
        "(!) Punição Celestial custa 15 PA",
        "Reduz para 15 o custo em PA da Punição Celestial de Freya."),
    "infinite-ap-attacks": (
        "(!) PA e ataques infinitos",
        "Remove o custo em PA e o limite de ataques em sequência nas "
        "batalhas."),
    "battle-menu-always": (
        "(!) Menu de batalha sempre disponível",
        "Remove o tempo de espera do menu de batalha, para que ele possa "
        "sempre ser aberto."),
    "dupe-attacks": (
        "(!) Repetir ataques",
        "Permite atribuir o mesmo ataque a vários espaços de ataque."),
    "100-percent-drop-rate": (
        "(!) 100% de chance de itens",
        "Garante os itens de partes quebradas e de chefes."),
    "negate-encounters": (
        "(!) Evitar encontros",
        "Aplica permanentemente o efeito da pedra de selo Lei do Ar "
        "Elusivo."),
    "hold-circle-float": (
        "(!) Segurar Círculo para flutuar",
        "Permite que o personagem flutue após pular enquanto Círculo estiver "
        "pressionado."),
    "equip-everything": (
        "Todos podem equipar tudo",
        "Permite que qualquer personagem use qualquer armadura e arma."),
    "ether-set-effects": (
        "Efeitos do conjunto de Éter",
        "Dá efeitos passivos às quatro peças do conjunto de Éter."),
    "angel-slayer": (
        "Mata-Anjos",
        "Altera a Mata-Anjos para permitir 3 ataques."),
    "angel-slayer-passive": (
        "Efeito passivo da Mata-Anjos",
        "Troca o dano aleatório da Mata-Anjos pelo efeito \"Pode converter o "
        "dano causado em HP\"."),
    "restore-all-sealstones": (
        "Restaurar uma pedra de selo libera todas",
        "Libera todas as pedras de selo quando qualquer uma é restaurada."),
    "no-limit-sealstone-withdrawals": (
        "Sem limite para retirar pedras de selo",
        "Remove o limite de trocas; o número pode ficar negativo."),
    "99-skill-points": (
        "99 pontos de habilidade",
        "Dá a todos os personagens 99 pontos no menu de habilidades."),
    "all-items-99": (
        "99 de todos os itens",
        "Ajusta todos os itens comuns para 99 quando o menu Itens é aberto."),
    "unlocked-items-99": (
        "99 dos itens que você tem",
        "Ajusta para 99 os itens que você já possui quando o menu Itens é "
        "aberto. 99 de todos os itens tem prioridade se as duas opções "
        "estiverem marcadas."),
}
