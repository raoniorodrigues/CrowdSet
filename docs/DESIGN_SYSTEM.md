# Design System e contrato visual
Referência executável: `references/design/prototipo.html`. Capturas em `references/design/screens/`. O HTML é demonstrativo, não código a promover diretamente para produção.

## Tokens
Fundo #101216, superfície #1d2129, destaque #c5f575, secundária #9299a6, borda #30343d, texto #edf0f3. Inter para interface, JetBrains Mono para cifras (embarcar fontes/licenças; fallback local no protótipo). Lucide para ícones. Sem imagens decorativas, player, capas, blur, fundos animados. Tema claro e alto contraste com tokens equivalentes. Contraste e fonte ajustável; targets de toque confortáveis, mesmo que controles pareçam compactos.

## Telas e comportamento
| Tela | Conteúdo e ações |
|---|---|
| Home | Marca NC2, estado local, criar sessão/participar/individual, contagem biblioteca/setlists, busca, último repertório, nav global Início/Cifras/Sets/Palco/ADM |
| Biblioteca | Busca local por título/artista/letra, lista virtualizada, filtros/ordem, abrir cifra e cadastrar se ADM |
| Repertórios | Voltar no topo, repertórios, detalhes e ordem, reordenar e editar tom por item, iniciar sessão; sem nav global na leitura |
| Palco | Ver contrato abaixo |
| Sala | Criar/descobrir sessão, código/confirmar identidade, status músicos, versões faltantes, começar/encerrar |
| Dispositivos | Pedal HID, testar/aprender/mapear comandos, conexões de sessão, atualizações de acervo separadas |
| ADM | PIN local, biblioteca, setlists, importador, editor, transferências, backup |
| Importador | Selecionar arquivo/colar, extração local, metadados sugeridos, avisos de ambiguidades e confirmação |
| Editor | Título/artista/tom/BPM, texto monospace, blocos, desfazer/refazer, rascunhos, prévia, salvar versão |
| Backup | Exportar/compartilhar/restaurar; prévia de alterações e conflitos |
| Configurações | Tema, fonte, modo visual, pedal, manter tela ligada, preferências |
| Histórico | Últimas músicas, navegação e revisões, conforme paridade |

## Contrato obrigatório do palco
- Nenhuma barra inferior global (Início/Cifras/Sets/Palco/ADM); nenhuma barra de busca, card decorativo ou faixa de próxima música permanente. A área de cifra ocupa todo o espaço restante, sem margens exageradas.
- Cabeçalho compacto: seta voltar esquerda; título e repertório/status central; tom à direita. Líder: grupo `− | Dm ▾ | +`, cada toque ±1 semitom, tocar no tom abre seletor modal que fecha ao escolher. Restaurar original no seletor. Seguidor: tom somente leitura, sem ± ou seletor. Ações de líder também protegidas pelo protocolo, não só UI.
- Rodapé mínimo: Anterior, indicador de posição, Próxima; botões visualmente menores com alvo de toque adequado. No modo seguidor, controle da posição compartilhada não permitido; modo independente deve ser acessível ao sair/voltar, conforme auditoria.
- Cifras: acordes alinhados às letras, seções discretas, repetições preservadas, tablatura monoespaçada e imagens. Não forçar todos os conteúdos a cartões ou colunas. Fonte configurável e zoom; opções secundárias em menu sob demanda (não ocupam espaço permanente). Paginação lógica sincronizada separada de scroll/layout de cada tela.
- Celular vertical: leitura integral, uma coluna. Tablet vertical: mais conteúdo, não ampliar margens. Tablet horizontal: painel de repertório opcional recolhido por padrão; leitura usa a largura útil. Colunas somente se não quebrarem a continuidade da cifra ou tablatura. O mockup tablet mostra alternativa com painel aberto.
- Estados: sem conexão mantém última cifra; reconexão recebe estado atual; indicação pequena e clara, sem bloquear leitura. Nenhuma sobreposição automática permanente durante o show.

## Aceitação visual
Capturar telas 360x640, 390x844, tablet 800x1280, 1024x768. Validar fontes grandes, nomes extensos, contraste, orientação, teclado, áreas seguras, gestos e botões. Não exigir identidade pixel-perfect em todos os tamanhos; preservar hierarquia e área musical. O protótipo usa fontes de fallback e símbolos simples; produção deve usar fontes e ícones locais aprovados.
