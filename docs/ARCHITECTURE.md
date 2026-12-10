# Arquitetura proposta
React + TypeScript strict + Vite, Capacitor Android, Kotlin para integrações nativas, SQLite interno, Tonal.js (validar), ChordPro/AST musical, CSS/Tailwind seletivo, Lucide, CodeMirror sob demanda, JSZip ou equivalente com limites, Vitest/Playwright e testes Android/ADB. Sem backend externo. Se navegador necessário, adaptador IndexedDB isolado; SQLite nativo é fonte de verdade no APK.

Separar módulos domain (song, setlist, session, music), application (use cases), infrastructure (SQLite, importação, cache, transporte, HID, backups), UI (design system, páginas) e native Android. Interfaces Repository, MusicParser, Transposer, StageTransport, AdminTransfer, InputManager. Sem acoplar domínio a React ou plugin. Gerenciar lifecycle e permissões de Android; dependências externas somente build, nenhuma CDN runtime. Nearby pode exigir Play Services e coletar métricas; avaliar alternativa LAN/hotspot para aparelhos sem GMS e política de privacidade. Nenhum serviço próprio externo.

Inicialização: abrir DB e migração incremental, carregar metadados; ao escolher repertório, pré-carregar texto/AST com cache limitado e só renderizar cifra atual. Anexos lazy; não embutir grandes blobs na RAM. Pipeline de importação e PDF/OCR em worker/serviço sob demanda. Revisão antes de salvar. Parser preserva fonte e warnings. Transporte de palco separado do envio administrativo. Evitar polling e trabalho desnecessário em background.

Android: Java 21 no ambiente observado, validar AGP/Gradle/Capacitor/plugins; API 26 como alvo inicial desejado, não promessa de suportar todos os dispositivos. Fixar versões estáveis e registrar licenças. Não assumir que API 37 do emulador garante compatibilidade com API antiga.

## Implementacao incremental (2026-12-10)

A Home le contagens e ate tres repertorios recentes por um plugin Capacitor nativo (`CatalogStoragePlugin`) sobre SQLite privado do Android; nenhum backend, CDN ou telemetria foi adicionado. O schema inicial de contagem ainda e provisoria e nao substitui o modelo proposto acima: nao consolidar tabelas, migracao, IDs ou anexos antes de inventariar a fonte legada. Na ausencia de conteudo a Home reporta os valores reais 0/0. A consulta SQLite foi instalada e observada no emulador; importacao e preservacao de dados continuam sem validacao.
