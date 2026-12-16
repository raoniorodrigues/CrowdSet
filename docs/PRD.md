# PRD — CrowdSet
Produto gratuito para músicos e grupos de qualquer estilo: APK Android instalável, interface web moderna, sem dependência de internet ou banco externo. Dados locais em cada aparelho. Os repertórios BOI do pacote atual servem somente como exemplos de demonstração. O líder deverá coordenar repertório, música, página e tom em sessões; os demais acompanham; modo individual existe sem afetar sessão. Não é um player de áudio.

## Requisitos P0
- Preservar funcionalidades verificadas no PHP, inclusive ON/ESC/OFF/ADM, busca, histórico, navegação, paginação, imagens e tonalidade. Auditar comportamentos específicos antes de substituí-los.
- Biblioteca: busca título/artista/letra, visualização textual e anexos, modo acordes/baixo, fonte, temas, tela ligada durante palco, navegação anterior/próximo e gestos legados opcionais.
- Setlists: criar, renomear, duplicar, excluir, ordenar (arrastar e soltar ou botões), inserir/remover itens, permitir repetição da mesma música, tom por item/repertório, consultar sem conexão.
- ADM local com PIN (proteção de edição, não autenticação remota): cadastro manual, copiar/colar, TXT/ChordPro/HTML seguro, editor textual e por blocos, prévia e validação, versões e restauração. PDF textual e importação em lote após fluxo básico; OCR local futuro, sob demanda.
- Importador: classificar metadados, linhas de acordes/letra/tab, seções, inversões, extensões, repetições, anotações. Preservar espaços/âncoras e original bruto, sugerir tom sem inventar, marcar ambiguidades. Nunca excluir material sem revisão. Separar parser de renderização.
- Transposição: Tonal.js avaliado contra motor legado; preservar sufixos/inversões, letras e tabs; seleção direta, −/+ semitom, restaurar tom. Somente líder muda tom compartilhado durante sessão. Músicos recebem atualização; sem controles ativos.
- Palco: criar/participar sessão local, descoberta e autorização, conferência de biblioteca, transferência do que falta antes de tocar, reconexão e modo independente. Pedal HID configurável, aprendizado de comando e deduplicação.
- Administração entre dispositivos: Nearby/Bluetooth, atualização de cifras, repertórios e anexos, comparar versões, revisar conflitos, transferência incremental. Não bloquear leitura de palco.
- Backup local exportável e importável; distribuição privada do APK sem necessidade de recompilar para atualizar cifras.
- UX e performance conforme documentos próprios. Nada depende de nuvem, CDN ou serviços externos em tempo de execução.

P1/P2: PDF, importação em lote, OCR, MIDI, graus/Nashville, transferência de liderança e Wi-Fi alternativo conforme POCs. Prioridades podem ser ajustadas sem descartar requisitos de legado. Não confundir P2 com autorização para perder feature existente.
