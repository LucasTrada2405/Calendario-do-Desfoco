# Calendário do Desfoco. ACESSE: https://lucastrada2405.github.io/Calendario-do-Desfoco/

Um aplicativo web moderno, progressivo (PWA) e interativo inspirado no design Material You, desenvolvido para gerenciar e consultar o sistema temporal alternativo do **Calendário do Desfoco (C.D.)**.

O aplicativo roda a lógica em Python diretamente no navegador através do **PyScript**, combinando uma interface elegante em tema amarelo (com suporte a modo claro e escuro) e armazenamento local para compromissos.

---

## Funcionalidades

- **Calendário Interativo:** Navegue pelos 13 meses do ano do Desfoco (com 28 dias cada, totalizando 364 dias).
- **Agenda de Compromissos:** Adicione, edite ou remova eventos por dia, com opção de repetição anual automática.
- **Calculadora e Conversor Completo:**
  - Conversão bidirecional entre o Calendário Gregoriano (C.G.) e o Calendário do Desfoco (C.D.).
  - Contagem regressiva precisa baseada na data atual do sistema.
- **PWA (Progressive Web App):** Pode ser instalado diretamente na tela inicial do celular ou computador para uso offline.
- **Tema Dinâmico:** Interface otimizada em tons de amarelo com suporte nativo ao modo escuro do sistema.

---

## Estrutura do Projeto

- `index.html`: Interface principal do aplicativo estruturada em abas.
- `style.css`: Estilização moderna e responsiva com variáveis de cores e tema amarelo.
- `app.js`: Lógica de interface, gerenciamento de abas e integração com o armazenamento local (`localStorage`).
- `app.py` & `calendario_do_desfoco.py`: Motor em Python responsável por toda a matemática temporal e conversões de datas.
- `manifest.json` & `sw.js`: Configurações de PWA para instalação como aplicativo.
