# Conectar uma nova empresa

Use uma instalação por empresa. Para começar, siga o [guia de implantação](DEPLOY.md) e abra **Conexões → Conecte sua empresa**. Os serviços compartilham um volume de dados da instalação. Somente o executor editorial recebe o volume de login do Codex. Cada empresa usa domínio, segredos, contas, volumes e arquivos próprios.

## 1. Identidade e política comercial

Em **Marca e agentes**, informe os serviços, a região, o público, a voz e as afirmações que têm respaldo. Configure o site, a página de destino, o canal social e as cores. Envie os materiais autorizados pela biblioteca e selecione o logo. Prefira contraste alto entre cor primária e fundo.

Uma gráfica que atende empresas pode cadastrar “impressão em casa” e “impressora doméstica” em **Temas excluídos**. Em **Restrições**, pode pedir aos agentes que ensinem o cliente a preparar um arquivo e escolher o papel sem sugerir alternativas que dispensem o serviço. Inclua sinônimos relevantes. A triagem textual ignora acentos, pontuação e caixa. A revisão do sentido depende dos agentes e da pessoa que aprova.

Cadastre páginas públicas como fontes da marca. Use apenas pilares públicos, pois a pesquisa ao vivo recebe o segmento, os pilares, o canal e o idioma. Evite dados pessoais nos campos editoriais. Defina quantidade e intervalo de publicação no calendário.

## 2. IA

A imagem instala o Codex CLI e inclui as skills do projeto. Após subir a stack pelo Compose, execute no servidor:

~~~sh
sh scripts/connect_codex.sh
~~~

O script preserva uma sessão existente e verifica a gravação no volume. Para Portainer, use o [guia com os comandos individuais](IA.md). Autorize o dispositivo na conta da empresa. Confira o modelo disponível e sua cota. O painel exibe a última verificação de login, refeita a cada dez minutos quando o executor está livre. Atualizar o estado lê a última verificação gravada. Login confirmado não implica disponibilidade de créditos.

### Narração de Reels

A voz começa desligada, inclusive em instalações que já têm uma chave. A trilha instrumental e os efeitos de transição são criados no servidor. Para habilitar a narração em Reels educativos, use uma marca com idioma pt-BR.

1. Em **Conexões**, selecione **Marin** ou **Cedar**. Mantenha **Geração de texto** em **Assinatura ChatGPT / Codex** para usar a chave só na voz.
2. Salve a chave da empresa no campo de API. Não é preciso escolher o modelo de voz. O servidor envia o roteiro falado e as instruções de interpretação para o modelo `gpt-realtime-2.1-mini` pela API da OpenAI. O projeto da chave precisa de acesso ao modelo e saldo. Cada geração pode ter custo, inclusive uma tomada descartada.
3. Confira a voz e a sincronização em **Estúdio**. A legenda de uma peça narrada identifica a voz gerada por IA. A publicação exige aprovação humana.

O diretor decide quando a explicação ajuda a entender a ação. O sistema valida roteiro e duração antes da animação. Se a transcrição divergir ou a fala não couber, a produção para para revisão. O executor reutiliza uma gravação idêntica por até sete dias. Arquivos antigos são removidos ao gerar uma nova voz. Para parar novas chamadas, escolha **Desligada**. Isso preserva os vídeos existentes.

### Consumo por peça

Abra **Ver consumo** no cartão. O total soma entradas e saídas registradas pelo Codex. As entradas reutilizadas já estão incluídas. As variações de cinco horas e da semana são estimativas em pontos percentuais da conta compartilhada. Renovação de janela, ausência de dados ou atividade simultânea limitam a medição. A cobrança de voz fica separada. O histórico anterior à atualização não é reconstruído.

## 3. Google e Meta

| Recurso | O que configurar | Como verificar |
|---|---|---|
| [GA4, Search Console e Sheets](GOOGLE.md) | IDs em Marca e JSON da conta de serviço em Conexões | Verifique a leitura da propriedade e do site e a escrita na planilha de teste. |
| [Instagram profissional](INSTAGRAM.md) | Aplicativo Meta da empresa, ID e token do Instagram Login | Verifique o perfil com publicação desligada. Revise a primeira mídia antes de ativar. |
| Perfil da Empresa no Google | Aplicativo Web OAuth, segredo e URL de retorno própria | Conecte, selecione unidades e solicite sincronização. |
| [Blog](BLOG.md) | Site, fontes e destino SSH da empresa com chave do servidor fixada | Gere uma proposta, confira a capa e valide primeiro em homologação. |

### Perfil da Empresa

1. Use um projeto Google Cloud com [acesso às APIs do Perfil da Empresa](https://developers.google.com/my-business/content/prereqs). Configure consentimento e as APIs de gestão de contas, informações empresariais e avaliações. A aplicação usa o escopo business.manage.
2. Em **Perfil Google**, copie o endereço de retorno. Ele usa HTTPS e o domínio CML_DOMAIN, com o caminho /api/growth/business/callback. Registre o endereço exato no cliente OAuth do tipo Web.
3. Salve ID e segredo no formulário. Autorize no mesmo navegador com a conta responsável pelas unidades. A autorização é vinculada à sessão administrativa por dez minutos. Após conectar, selecione as unidades e sincronize.
4. As avaliações recentes das unidades selecionadas entram na fila. Com Codex habilitado, o texto público e a nota entram na preparação da resposta. Confirme antes que sua empresa autoriza esse processamento. O envio exige aprovação por padrão. A opção de envio automático se restringe a elogios considerados seguros de quatro ou cinco estrelas. Mantenha-a desligada se quiser decidir cada resposta.
5. Confira a situação no Google se houver envio incerto. Evite repetir o envio sem conferência.

## 4. Teste de aceitação

Envie uma pauta piloto, inspecione o conteúdo renderizado e teste a rejeição com criação do zero. Confira o estado no calendário. O painel separa autenticação, geração e publicação. Conectar um token não aprova peças. Não há compra automática de créditos nem mudança automática da assinatura para a API paga.

Para atualizar instalações existentes, faça antes um backup consistente do banco, dos volumes, do segredo mestre e da imagem anterior. Preserve os volumes durante a atualização. Veja [atualização e reversão](DEPLOY.md#atualização-e-rollback).
