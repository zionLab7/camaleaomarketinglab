# IA: Codex pela assinatura e API opcional

## Codex oficial

A aplicação chama `codex exec` no serviço editorial, com esquema JSON, ambiente reduzido e busca web liberada apenas para a descoberta editorial. Sua assinatura precisa oferecer acesso ao Codex e ter limites disponíveis. Não se usa um endpoint privado do ChatGPT nem se converte a assinatura em uma chave API.

1. No Portainer, abra o console do serviço **editorial**, usuário `cml`, modo interativo.
2. Execute `codex login --device-auth`.
3. Abra o endereço oficial exibido, entre na sua conta e autorize o código dentro do prazo. Se o recurso precisar ser habilitado na segurança da conta, avalie e habilite você mesmo. Não envie o código para terceiros.
4. Execute `codex login status` e confirme autenticação ChatGPT.
5. Defina `CML_CODEX_ENABLED=true` na stack e recrie o editorial preservando `codex_auth`.
6. Os modelos são configuráveis em `CML_CREATIVE_MODEL`, `CML_CREATIVE_FALLBACK_MODEL`, `CML_VISUAL_MODEL` e `CML_BLOG_CODEX_MODEL`. Use modelos disponíveis à sua conta. A imagem fixa a versão do CLI; atualize/teste antes de trocar.

## Uso do Codex e retomada

**Visão geral → Uso do Codex** mostra os percentuais usados nas janelas de cinco horas e semanal da conta conectada ao executor editorial. Os horários seguem o fuso do navegador. A conta pode ter atividade fora desta instalação. Os números representam o uso total informado para a conta.

O executor consulta o estado da conta a cada cinco minutos pelo CLI, sem gerar conteúdo. **Atualizar** solicita nova leitura, com intervalo mínimo de 30 segundos. Sem resposta, a última leitura fica sinalizada como desatualizada. Confira a sessão do executor se a informação continuar indisponível.

Com o limite atingido, o executor pausa a criação. Após confirmar disponibilidade nas duas janelas, recupera os rascunhos interrompidos pela cota. **Retomar pendências** pede uma conferência adicional e mantém a solicitação caso a conta continue bloqueada. Erros de arquivo, autenticação ou revisão exigem diagnóstico próprio. Publicações já aprovadas continuam no fluxo de publicação.

A fila usa a mesma execução e os resultados válidos guardados. No blog, a pesquisa, o plano, o texto e a ilustração podem ser reaproveitados por seis horas com entradas idênticas. A tabela local `codex_usage` acumula contagens por dia UTC, etapa e modelo quando o CLI as informa. A entrada em cache já faz parte da entrada total.

O ritmo do painel controla as reservas. O blog busca horários até o fim do dia seguinte, com pelo menos duas horas de antecedência. O Instagram considera hoje e os próximos seis dias. A produção automática usa o histórico para equilibrar três carrosséis, dois Reels e dois posts estáticos a cada sete peças. Briefings com formato explícito têm prioridade. Antes de aprovar com ressalvas, leia o parecer. O painel registra a decisão e valida a integridade dos arquivos.

O volume contém autorização persistente da conta. Proteja console, backups e Portainer. Use uma conta autorizada por instalação; não distribua um auth.json em repositórios ou para usuários do projeto.

## API OpenAI opcional

Em **Conexões → OpenAI**, escolha API, informe modelo e chave privada. Há cobrança separada pela OpenAI. Essa configuração atende **artigos**; a equipe social continua exigindo o Codex. O aplicativo não faz geração automática de imagens pela API. O operador pode substituir/remover a chave pelo painel.

Não há LLM local. Renderizar HTML, vetores e vídeo com Chromium/FFmpeg é processamento local de mídia, não inferência de modelo.

Referência oficial consultada: [Autenticação Codex](https://developers.openai.com/codex/auth/). Recursos, planos, limites e disponibilidade podem mudar; confira sua conta antes de prometer operação contínua.

## Pesquisa e uso da assinatura

A descoberta exige que os registros de busca confirmem a abertura de páginas. Menções em trechos de resultados não bastam. A análise de desempenho agrupa métricas por formato e janela de 24 h, 72 h e 7 dias. Só destaca extremos com pelo menos quatro medições comparáveis e variação. Repete a análise após seis horas ou quando os dados, a marca ou a skill mudam. O briefing e o material de revisão são reduzidos conforme a função. O sistema salva etapas para retomar um trabalho interrompido.

Um conteúdo pode exigir várias chamadas, inclusive pesquisa, revisão e uma segunda rodada. A biblioteca pode tentar criar um elemento gráfico adicional por dia após uma peça social passar pela revisão visual. As capas de artigos também podem fornecer elementos reutilizáveis. A geração é feita com formas declarativas e renderização local. O modelo não executa scripts de renderização.

Ao identificar falta de créditos ou limite, o executor consulta os indicadores de cota. Se houver janela esgotada, aguarda a renovação e mais um minuto. Sem horário disponível, aguarda duas horas. Rascunhos automáticos com horário futuro podem ser retomados. Para pedidos manuais ou horários vencidos, confira Campanhas. A publicação de material aprovado segue em serviço separado.
