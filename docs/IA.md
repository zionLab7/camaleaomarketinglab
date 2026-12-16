# IA: Codex pela assinatura e API opcional

## Codex oficial

A aplicação chama `codex exec` no serviço editorial, com esquema JSON, ambiente reduzido e busca web liberada apenas para a descoberta editorial. Sua assinatura precisa oferecer acesso ao Codex e ter limites disponíveis. Não se usa um endpoint privado do ChatGPT nem se converte a assinatura em uma chave API.

1. No Portainer, abra o console do serviço **editorial**, usuário `cml`, modo interativo.
2. Execute `codex login --device-auth`.
3. Abra o endereço oficial exibido, entre na sua conta e autorize o código dentro do prazo. Se o recurso precisar ser habilitado na segurança da conta, avalie e habilite você mesmo. Não envie o código para terceiros.
4. Execute `codex login status` e confirme autenticação ChatGPT.
5. Defina `CML_CODEX_ENABLED=true` na stack e recrie o editorial preservando `codex_auth`.
6. Os modelos são configuráveis em `CML_CREATIVE_MODEL`, `CML_CREATIVE_FALLBACK_MODEL` e `CML_BLOG_CODEX_MODEL`. Use modelos disponíveis à sua conta. A imagem fixa a versão do CLI; atualize/teste antes de trocar.

A rotina passa a preencher lacunas dos próximos seis dias, conforme o volume diário de cada canal definido em Calendário editorial → Ritmo de publicação. Aumentar esse volume amplia a geração e o consumo da assinatura/API escolhida. O estrategista escolhe o formato em função do conteúdo, salvo quando o briefing fixa um formato. Blog exige ao menos uma fonte editorial configurada. Esgotamento de limites gera erro/retentativa; não aciona cobrança por API automaticamente.

O volume contém autorização persistente da conta. Proteja console, backups e Portainer. Use uma conta autorizada por instalação; não distribua um auth.json em repositórios ou para usuários do projeto.

## API OpenAI opcional

Em **Conexões → OpenAI**, escolha API, informe modelo e chave privada. Há cobrança separada pela OpenAI. Essa configuração atende **artigos**; a equipe social continua exigindo o Codex. O aplicativo não faz geração automática de imagens pela API. O operador pode substituir/remover a chave pelo painel.

Não há LLM local. Renderizar HTML, vetores e vídeo com Chromium/FFmpeg é processamento local de mídia, não inferência de modelo.

Referência oficial consultada: [Autenticação Codex](https://developers.openai.com/codex/auth/). Recursos, planos, limites e disponibilidade podem mudar; confira sua conta antes de prometer operação contínua.

## Pesquisa e uso da assinatura

A descoberta exige que os registros de busca confirmem a abertura de páginas. Menções em trechos de resultados não bastam. A análise de desempenho agrupa métricas por formato e janela de 24 h, 72 h e 7 dias. Só destaca extremos com pelo menos quatro medições comparáveis e variação. Repete a análise após seis horas ou quando os dados, a marca ou a skill mudam. O briefing e o material de revisão são reduzidos conforme a função. O sistema salva etapas para retomar um trabalho interrompido.

Um conteúdo pode exigir várias chamadas, inclusive pesquisa, revisão e uma segunda rodada. A biblioteca pode tentar criar um elemento gráfico adicional por dia após uma peça social passar pela revisão visual. As capas de artigos também podem fornecer elementos reutilizáveis. A geração é feita com formas declarativas e renderização local. O modelo não executa scripts de renderização.

Ao identificar falta de créditos ou limite, o executor consulta os indicadores de cota. Se houver janela esgotada, aguarda a renovação e mais um minuto. Sem horário disponível, aguarda duas horas. Rascunhos automáticos com horário futuro podem ser retomados. Para pedidos manuais ou horários vencidos, confira Campanhas. A publicação de material aprovado segue em serviço separado.
