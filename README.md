# CrowdSet

**Status: em construção.** CrowdSet é um app gratuito para músicos e grupos de qualquer estilo organizarem cifras e repertórios e acompanharem apresentações. O logo está em [`references/design/crowdset-logo-original.jpg`](references/design/crowdset-logo-original.jpg). Os repertórios BOI incluídos no banco atual são somente exemplos de demonstração.

O app é offline-first: no Android, a interface React/TypeScript roda dentro do Capacitor e usa SQLite no próprio aparelho. Não exige conta, servidor, banco remoto ou CDN, e o projeto não adiciona telemetria própria. CrowdSet não é um player de áudio.

## O que já funciona

- Biblioteca local e busca por título, ignorando caixa, acentos e espaços extras. A busca atual não consulta letras nem acordes.
- Consulta de repertórios e suas músicas na ordem importada, preservando posições repetidas.
- Leitura de cifras paginadas, navegação entre páginas e músicas e pré-carregamento do repertório antes de tocar.
- Transposição de cifra em semitons durante a leitura e seletor de tonalidade.
- Acesso ADM protegido por PIN local para salvar o tom padrão de uma música ou uma configuração específica por repertório.
- Tela de palco sem navegação global, ajuste da cifra à área disponível e tela mantida ligada durante a leitura.
- Armazenamento SQLite local e atualização que preserva os dados existentes.

## Em construção e planejado

Os itens abaixo fazem parte do escopo do CrowdSet, mas ainda não estão disponíveis como funcionalidades completas:

- **Biblioteca e editor:** cadastrar, editar, organizar e remover músicas; colar ou importar cifras; pré-visualizar e revisar alterações e versões.
- **Importação:** interpretar cifras e metadados mantendo o texto original; avisar sobre ambiguidades; ampliar formatos com TXT, ChordPro e PDF. OCR é uma possibilidade futura, ainda dependente de avaliação.
- **Repertórios:** criar, renomear, duplicar, ordenar e editar sets, adicionar ou remover músicas e repeti-las; definir tonalidade por música ou repertório.
- **Sessão de palco entre aparelhos:** criar ou participar de uma sessão local, com um líder controlando repertório ativo, música, página e tom enquanto os demais acompanham. Inclui descoberta e autorização, conferência do conteúdo, preparação antes do show e reconexão. A sincronização não está implementada.
- **Pedal Bluetooth HID:** suporte planejado para pedais como o M-VAVE Cube Turner. A intenção é avançar e voltar páginas ou cifras do repertório ativo por comandos do pedal, com mapeamento configurável e uso durante a sessão. A integração ainda precisa ser implementada e comprovada em aparelhos físicos.
- **Transferência entre aparelhos:** enviar cifras, repertórios e anexos localmente, comparar revisões, revisar conflitos e retomar transferências interrompidas.
- **Backup e restauração:** exportar e importar um pacote versionado, validar e revisar as mudanças e restaurar os dados de forma transacional.
- **Preferências e recursos adicionais:** histórico, anexos/imagens, controles de leitura e temas; recursos como importação em lote, MIDI e cifras Nashville dependem de priorização e validação.

Consulte [`PLANS.md`](PLANS.md) para o roadmap e [`docs/`](docs/) para requisitos, arquitetura, paridade e evidências. Nearby, Bluetooth HID, transferência, sincronização, backup e restauração não devem ser considerados prontos até a implementação e validação física documentadas.

## Dados de demonstração

O banco de demonstração atual contém 377 cifras e 25 repertórios provenientes da migração BOI. Eles ajudam a exercitar busca, leitura, paginação e navegação por repertórios; não são o catálogo oficial do CrowdSet. O material de origem em `legacy/` é somente referência local e não deve ser publicado ou redistribuído. Veja [`docs/MIGRATION_REPORT.md`](docs/MIGRATION_REPORT.md) para as evidências da migração.

## Desenvolvimento

- `npm.cmd run build` compila TypeScript e a interface web.
- `npm.cmd run android:debug` sincroniza Capacitor e gera `android/app/build/outputs/apk/debug/app-debug.apk`.
- `npm test` executa os testes de música e migração.

O app usa React, TypeScript, Vite, Capacitor, Kotlin/SQLite e Tonal.js. Consulte [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), [`docs/DATABASE.md`](docs/DATABASE.md) e [`docs/TEST_PLAN.md`](docs/TEST_PLAN.md) para detalhes técnicos e evidências atuais.
