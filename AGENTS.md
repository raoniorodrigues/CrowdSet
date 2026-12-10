# Instruções permanentes para agentes

- Leia README, PLANS e todos os documentos de docs/ antes de implementar. Abra o HTML e as capturas em references/design. As decisões explícitas de produto prevalecem sobre mockups e código legado.
- Não modifique legacy/; faça engenharia reversa e mantenha matriz de paridade com evidência e testes. Não publique acervo, credenciais ou código privado.
- Offline-first, local-first, performance-first, mobile-first, stage-first. APK Android com interface web embarcada; sem banco/servidor externo, CDN, conta online obrigatória ou telemetria própria. Verifique dependências de terceiros e informe coleta/dependências de plataforma.
- Preferência técnica: React/TypeScript strict/Vite/Capacitor/Kotlin/SQLite/Tonal.js; valide compatibilidade, licenças, tamanho e alternativas. Não instale dependências sem justificar. Fixe versões/lockfile. Não imponha bibliotecas pesadas para detalhes triviais.
- Tela de leitura: nunca barra global de navegação, nunca cards decorativos; cabeçalho mínimo (voltar, título, repertório, tom); rodapé somente Anterior, posição, Próxima; áreas de toque acessíveis. Líder exclusivo da mudança de tom em sessão; seguidor não envia comando de palco. Modo individual autônomo não altera sessão. Confirme a política de tonalidade individual com usuário antes de definir comportamento final (a regra exclusiva do líder é obrigatória na sessão).
- Não confunda protótipo com funcionalidade. Use provas físicas para Nearby, Bluetooth HID, transferências, reconexão e desempenho. Não invente resultados.
- Migração preserva conteúdo bruto, IDs, anexos, ordem, duplicatas, paginação e tonalidade. Atualização APK não apaga dados. Backup/restauração transacional e revisável.
- Importe/normalize uma vez, não no show. Conteúdo desconhecido preservado; nunca renderize HTML arbitrário, nem execute código recebido. Valide pacotes, tamanhos e caminhos; não extraia ZIP inseguro.
- Teste mudanças, registre decisões/riscos e atualize PLANS e matriz de paridade. Faça entregas incrementais com evidência e commits locais; não execute ações destrutivas sem autorização.
