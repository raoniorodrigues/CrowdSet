# Fase 0 — auditoria de repositório e ambiente

Data da verificação: 2026-12-09. Escopo: auditoria; nenhum arquivo em `legacy/` foi alterado. Nenhuma dependência foi instalada. Nenhum recurso nativo ou teste físico foi declarado como implementado.

## Repositório e entradas

- Instruções lidas: `AGENTS.md`, `README.md`, `START_CODEX.md`, `PLANS.md` e todos os nove documentos Markdown de `docs/` (Architecture, Database, Design System, Legacy Features, Performance, PRD, Sync Protocol, Test Plan e este relatório).
- Protótipo `references/design/prototipo.html` aberto no Chrome a partir do caminho local e inspecionado; 13 capturas PNG em `references/design/screens/` abertas e revisadas; também lido `references/design/VALIDACAO.md`.
- A pasta `scripts/` e `tests/` estão vazias (nenhum arquivo retornado por `rg --files`). Não há `package.json`, lockfile, projeto Android, wrapper Gradle ou implementação app no estado inicial.
- Git responde `2.54.0.windows.1`; repositório ainda sem commit inicial. Nenhuma alteração anterior rastreada foi sobrescrita.

## Legado e limite da paridade

`legacy/` contém somente `COLOCAR_LEGADO.txt` (53 bytes). O marcador não contém os fontes PHP nem a base de dados. Logo não foi possível validar nomes de rota, linhas, regras, formato CSV/TXT, encoding, IDs, contagens, anexos, scripts ou testes do legado. A tabela em `LEGACY_FEATURES.md` foi revisada para separar requisito hipotético de evidência real; cada linha segue bloqueada até a fonte ser fornecida. Os números de 1.419 entradas, 377 TXT e 25 sets são referências antigas no starter kit, não inventário atual; 377/25 no HTML são dados de demonstração.

## Ambiente observado

| Item | Evidência local | Resultado/limite |
|---|---|---|
| Windows | `adb version` informa Windows 10.0.26300 | Host Windows |
| Node.js | `node --version` → v24.22.1 | Atende o requisito atual de Node 24+ do Capacitor 9 e o piso Vite 8 (20.19+/22.12+); versão do npm observada à parte |
| npm | `npm.cmd --version` → 11.19.1 | Compatível com a instalação de deps da stack; Capacitor 9 documenta npm 12, então a opção compatível com este host é Capacitor 8 até atualizar npm/verificar comportamento |
| Python | `python --version` → 3.15.1 | Disponível; Pillow não instalado, por isso inspeção foi visual direta no app de imagens, sem dependência adicional |
| Git | `git --version` → 2.54.0.windows.1 | Disponível |
| JDK/Javac | `java -version`, `javac -version` → 21.0.12.1 | Java efetivo do PowerShell é 21; `JAVA_HOME` não estava definido na sessão. START_CODEX relata Java 26 instalado também, portanto repetir em shell limpo antes do Gradle |
| Gradle | `Get-Command gradle` vazio; sem cache `~/.gradle/wrapper/dists` visível | Gradle não está no PATH/cache observado; projeto Capacitor deve fixar wrapper depois de selecionar versão e resolver dependências |
| Android SDK | `C:\Users\Kobas\AppData\Local\Android\Sdk` existe | Plataformas `android-37.0`; build-tools `36.0.0` e `38.0.0-rc1`; cmdline-tools `latest`; ADB 37.0.3 |
| AVD | `emulator -list-avds` → `Medium_Phone_API_37.0` | Imagem disponível, ainda não inicializada/testada |
| Dispositivo físico | `adb devices -l` não lista dispositivos | Sem validação em hardware |
| PHP | `Get-Command php` vazio | Não há executor PHP identificado no PATH; auditoria dinâmica do legado depende da entrega das fontes e runtime |
| Android Studio | Inventário do Windows mostra Android Studio 2026.1.2, sem abrir aplicativo | Confirmar caminho/binário e compatibilidade exata de AGP/Gradle no primeiro build; Capacitor 9 requer Studio 2026.1.4 (não comprovado neste host) |

Falha de shell: `npm` resolveu `npm.ps1` e foi bloqueado pela política de execução do PowerShell; `npm.cmd` funciona. Usar `npm.cmd` ou Git Bash, sem mudar política global.

## Stack: decisão preparatória

- **React + TypeScript strict + Vite + Capacitor Android:** combinação prevista no contrato. Node e Java atendem a fundação web e Capacitor 8 em princípio. Para não assumir que Capacitor 9 funciona com Android Studio 2026.1.2/npm 11, a trilha inicial recomendada é fixar Capacitor 8 e Vite/React/TypeScript após conferir as versões estáveis e gerar lockfile. Nenhum pacote foi instalado e nenhum build foi tentado: no estado inicial não existe projeto nem wrapper; executar scaffold/build implicaria downloads antes de obter o inventário legado prioritário.
- **Android API:** manter API 26 como piso de produto candidato, sujeito a teste de instalação, WebView, permissões e integrações num aparelho API 26. Capacitor 8 anuncia Android API 24+; isso por si só não comprova o piso de WebView disponível nos aparelhos-alvo.
- **SQLite:** escolher SQLite nativo como fonte de verdade no APK. `@capacitor-community/sqlite` declara licença MIT, mas usa SQLCipher nativo e traz opções de armazenamento web; o tamanho, licença/obrigações das dependências nativas e compatibilidade devem ser conferidos por versão/ABI. Não ativar criptografia/opções extras nem assumir o plugin final antes da POC. Não há backend.
- **Nearby Connections:** oferece comunicação P2P sem internet e encripta transporte, mas usa Google Play services, permissões perigosas/runtime que variam por API e coleta de métricas de uso e dados de dispositivo. Isso cria dependência de GMS e fluxo de privacidade; testar em hardware Android offline e avaliar fallback LAN/hotspot. Não foi feita POC.
- **Pedal Bluetooth HID:** começar investigando eventos de teclado Android/WebView e captura de `KeyEvent`; preferir sem plugin se o pedal emitir tecla de teclado padrão. Modelo M-VAVE Cube Turner e comportamento real ainda não testados; não alegar suporte HID até prova em aparelho e com palco em uso.
- **Tonal.js:** módulos declaram MIT, mas adequação ao formato legado é desconhecida sem corpus e motor original. Manter interface `Transposer`, comparar acordes e preservar grafia/baixos/extensões antes de adotar. Não foi instalado.
- **Fonts/icons/importação:** Inter, JetBrains Mono e Lucide devem ser embarcados localmente apenas após checagem de licença/arquivos e impacto. Nenhum recurso runtime de CDN. Não instalar Tailwind, editor, parser, JSZip ou outras bibliotecas antes de requisitos/limites e alternativa leve serem testados.

## Referências visuais e conflitos resolvidos

O conjunto mantém fundo `#101216`, superfícies `#1d2129`, destaque `#c5f575`, texto claro e cifras em monoespaçada; Home, Biblioteca, Sets, ADM, Editor, Sala, Dispositivos, Backup e orientações tablet foram vistos nas capturas fornecidas. Para produção prevalece `DESIGN_SYSTEM.md`/`AGENTS.md`: a tela de palco não terá navegação global, não terá faixa permanente nem card decorativo, usa cabeçalho compacto e rodapé apenas Anterior/posição/Próxima. A captura tablet horizontal inclui painel lateral/colunas como alternativa visual; painel fica recolhido por padrão e colunas só são aceitas se não interromperem cifra/tab. O HTML é demonstrativo: mostra conexões e pedal simulados, música fictícia, estado só em memória e não implementa parser, persistência, Nearby, HID ou Android.

Política obrigatória não resolvida: tonalidade em modo individual. A regra de sessão é definida (somente líder muda tom compartilhado); produto exige confirmação do usuário antes de fechar comportamento do tom individual. Não decidir implicitamente nesta fase.

## Riscos e próximos gates

1. **Bloqueador de Fase 0:** obter ZIP/extração PHP autorizada, incluindo dados anonimizados se necessário, sem modificar `legacy/`; então inventariar arquivos, linhas, encoding, formatos, contagens, relações, anexos e testes.
2. Confirmar JDK selecionado por `JAVA_HOME`, versão do Android Studio instalada no caminho real, `sdkmanager --list_installed`, build-tools/platform efetivas e compatibilidade Capacitor/AGP/Gradle.
3. Escolher versões exatas; justificar e então baixar dependências, gerar lockfile e realizar build debug/smoke em AVD. Rede/repositórios não foram exercitados nesta auditoria.
4. POCs separadas de SQLite/idempotência, Nearby/transferência offline, fallback e pedal simultâneo. Requerem pelo menos dois dispositivos físicos; AVD não comprova rádio, HID, reconexão ou latência real.
5. Teste visual automatizado/capturas nos quatro tamanhos do plano ainda não executado; as capturas fornecidas foram inspeção de referência, não evidência do app.

Nenhum teste de aplicação foi executado porque não há app/testes no checkout. Nenhuma meta de performance foi medida. Não foram criados commits.

## Atualizacao de retomada (2026-12-10)

Desde a auditoria inicial, o scaffold React/Capacitor foi criado e o APK debug foi compilado, instalado e inspecionado no emulador. A Home agora consulta contagens por plugin Capacitor/SQLite local. O banco novo contem somente tabelas provisoriais para contagens/listagem recente; nao e schema final nem importacao. Emulador reportou 0 musicas e 0 repertorios; `legacy/` segue sem fontes/dados. A primeira build encontrou AGP 8.13.0 com Gradle 9.7.1 (API interna incompatível); o wrapper foi fixado em Gradle 8.13 conforme a matriz oficial do AGP. Build debug final passou. Nenhum dispositivo fisico, corpus, Nearby, HID, migracao, paridade ou meta de performance foi validado.
