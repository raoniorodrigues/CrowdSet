# CrowdSet

CrowdSet é um app gratuito para organizar cifras e repertórios e acompanhar apresentações. Foi pensado para músicos e grupos de qualquer estilo; os repertórios BOI incluídos no banco de demonstração são apenas exemplos locais e não definem o público nem o uso do app.

O aplicativo é offline-first: no Android, a interface React/TypeScript roda dentro do Capacitor e usa SQLite no próprio aparelho. Não exige conta, servidor, banco remoto ou CDN. O código atual não adiciona telemetria própria. A comunicação de palco entre aparelhos ainda não está implementada; quando for desenvolvida, dependências de plataforma e permissões serão documentadas antes de tratá-la como disponível.

## Funcionalidades disponíveis

- Biblioteca local com busca por título, sem diferenciar maiúsculas, acentos ou espaços extras.
- Consulta de repertórios e suas músicas na ordem importada, incluindo ocorrências repetidas.
- Leitura de cifras com paginação, navegação entre músicas e preparação do repertório antes de iniciar a apresentação.
- Transposição temporária em semitons e seletor de tonalidade; acesso ADM local permite salvar tonalidade padrão da música ou do repertório.
- Tela de palco sem navegação global, com ajuste de conteúdo à tela e prevenção de suspensão durante a leitura.
- Banco SQLite inicial empacotado no APK; dados locais existentes não são substituídos em atualizações.

## Ainda em desenvolvimento

Cadastro e edição de músicas e repertórios, importador com revisão, sincronização de palco entre aparelhos, transferência de conteúdo, suporte a pedal Bluetooth, backup e restauração. Veja o estado e as evidências em [`PLANS.md`](PLANS.md) e nos documentos de [`docs/`](docs/).

## Dados de demonstração

O banco de exemplo atual contém 377 cifras e 25 repertórios oriundos da auditoria/migração BOI. Eles servem para demonstrar leitura, paginação, busca e reprodução de repertórios. Não são conteúdo editorial oficial do CrowdSet. A migração e a evidência de origem estão em [`docs/MIGRATION_REPORT.md`](docs/MIGRATION_REPORT.md); a fonte em `legacy/` permanece somente para referência local e não deve ser publicada ou redistribuída.

## Desenvolvimento

- `npm.cmd run build` compila TypeScript e a interface web.
- `npm.cmd run android:debug` sincroniza Capacitor e gera `android/app/build/outputs/apk/debug/app-debug.apk`.
- `npm test` executa testes de música e migração.

Consulte [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), [`docs/DATABASE.md`](docs/DATABASE.md) e [`docs/TEST_PLAN.md`](docs/TEST_PLAN.md) para arquitetura, armazenamento e cobertura/evidências atuais.
