# Handoff para Codex

Projeto: BoiNc2App, app Android offline-first para cifras. Leia `AGENTS.md`, `README.md`, `PLANS.md` e todos os documentos em `docs/` antes de implementar; compare com `references/design/prototipo.html` e capturas, especialmente `screens/01-home.png`.

## Estado verificado em 2026-12-10

- Home NC2 e navegacao de cinco abas implementadas; contagens consultam SQLite nativo via plugin Capacitor.
- APK debug compila e abre no emulador; barras nativas escuras e safe insets verificados. Evidencia em `home-android.png`; build com `npm.cmd run android:debug`.
- SQLite schema v1 e provisoriamente minimo. `legacy/` contem somente `COLOCAR_LEGADO.txt`; contagens atuais sao 0/0. Nao use dados ficticios.
- CRUD/importacao, migracao, parser, leitura real, sincronizacao Nearby, HID, backup e paridade continuam pendentes ou bloqueados. Nao altere `legacy/`.
- Politica de tom individual ainda depende de decisao do usuario; dentro da sessao somente o lider pode alterar o tom compartilhado.

## Proximo trabalho

1. Obter corpus legado autorizado, auditar formatos/IDs/anexos e atualizar a matriz de paridade antes de fechar o schema.
2. Expandir SQLite/repositories, CRUD/importacao revisavel e busca local com dados reais; preservar dados entre atualizacoes.
3. Implementar leitura de cifras conforme contrato stage-first; nao adicionar nav global/card/faixa permanente na tela de leitura.
4. Fazer POCs fisicas para comunicacao e pedal antes de declarar suporte. Atualizar `PLANS.md`, matriz e testes com evidencias reais.
