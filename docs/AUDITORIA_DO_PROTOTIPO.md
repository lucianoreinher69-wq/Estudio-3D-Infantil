# Auditoria técnica do protótipo atual

Esta auditoria registra limitações observáveis no primeiro index.html. O protótipo é uma prova de conceito, não uma versão estável nem um editor profissional.

## Bloqueios funcionais identificados

1. **Elenco e enquadramento:** as posições dos personagens são distribuídas por um intervalo muito largo, enquanto a câmera tem campo de visão e distância fixos. Com muitos personagens, vários podem ficar fora do quadro. É necessário calcular a composição com base no elenco ativo e no formato de saída.
2. **Troca de cena:** selecionar outra cena atualiza os campos e os personagens, mas não reconstrói o cenário correspondente. A prévia pode continuar mostrando o cenário anterior.
3. **Reprodução de projeto:** o botão de reprodução anima apenas a cena atualmente selecionada. Não existe ainda um sequenciador que avance automaticamente pelas cenas.
4. **Exportação:** a gravação captura o canvas atual e o áudio atual; não percorre todas as cenas, não compõe transições e não representa a duração total do projeto.
5. **Música por projeto:** a música é mantida no IndexedDB local do navegador. O projeto exportado em JSON ainda não inclui a mídia; a portabilidade entre aparelhos não está implementada.
6. **Persistência:** salvar depende principalmente de ações manuais e localStorage. Falta autosave com tratamento de quota, recuperação de falhas, migração de versões e backup/restauração.
7. **Duplicação e exclusão:** as operações precisam ser transacionais e preservar corretamente os arquivos de áudio associados. A exclusão de projeto não deve deixar mídia órfã.
8. **Biblioteca visual:** os personagens atuais são formas geométricas genéricas e emojis na interface, não modelos 3D finais com anatomia, rig, expressões e animações específicas.
9. **Animação:** o movimento atual é um salto senoidal simples aplicado ao grupo inteiro; não há caminhada articulada, dança coreografada, sincronização labial, interação ou keyframes.
10. **Cenários:** existem cinco fundos simplificados; ainda não há biblioteca de objetos, profundidade artística, iluminação por cena ou variações de ambiente.
11. **Formato e qualidade:** a câmera está configurada inicialmente para 16:9 e a gravação depende do suporte do navegador a MediaRecorder e WebM. Não existe pipeline de renderização final com perfis validados.
12. **Acessibilidade móvel:** é necessário testar controles por toque, redimensionamento, orientação, desempenho, armazenamento e interrupções no Android.

## Ordem de correção

### P0 — Integridade
- Introduzir modelo de projeto versionado e validação dos dados carregados.
- Corrigir seleção de cena para atualizar cenário, elenco, câmera e áudio.
- Implementar autosave seguro e feedback claro de salvamento.
- Corrigir duplicação, exclusão e associação de mídia.

### P1 — Composição e reprodução
- Criar cálculo automático de enquadramento para elenco ativo e proporções diferentes.
- Garantir margem de segurança para corpos e acessórios.
- Implementar reprodução sequencial de todas as cenas e reinício coerente.
- Construir uma linha do tempo real, com duração individual por cena.

### P2 — Exportação real
- Renderizar todas as cenas e transições na ordem do projeto.
- Sincronizar faixas de áudio com a linha do tempo.
- Detectar codecs suportados antes de iniciar; validar o arquivo final.
- Mostrar limitações e erros de forma compreensível.

### P3 — Qualidade de conteúdo
- Criar pipeline de modelos 3D com identidade visual consistente.
- Implementar rig e biblioteca de ações por personagem.
- Construir cenários em camadas, com objetos e iluminação.
- Adicionar câmera dirigida e transições.

## Regra de validação

Nenhum item será marcado como concluído apenas porque existe um botão ou uma opção visual. Deve funcionar no fluxo completo e ser testado em Android. Não chamar o protótipo atual de profissional antes de resolver os bloqueios P0 e P1 e validar exportação.


## Atualização de implementação — 25/12/2026

Itens já implementados no protótipo (ainda aguardando validação visual em navegador Android):
- Reprodução sequencial de cenas com duração individual e reinício do projeto completo.
- Enquadramento automático do elenco e recálculo ao redimensionar o palco.
- Presets de movimento por cena: dança, marcha, aceno, salto e balanço.
- Animações específicas adicionais para asas do pato, tromba do elefante, tentáculos da lula, caudas e orelhas.
- Legendas por cena desenhadas diretamente na prévia 3D, para aparecerem também na gravação.
- Backup e restauração dos projetos com os arquivos de música associados.
- Exportação WebM com verificação de arquivo vazio e encerramento das faixas de captura.

Pendências que continuam bloqueando a versão profissional:
- Substituir os animais geométricos provisórios por modelos 3D infantis consistentes, com rig e animações de qualidade.
- Evoluir os cenários para ambientes artísticos completos, com objetos e composição de profundidade.
- Aprimorar a análise musical: já há detecção simples de transientes graves, pulso de batida para movimentos de dança e estimativa visual aproximada de BPM; ainda faltam análise de compassos, onsets robustos, segmentação de música e coreografias por trecho.
- Criar transições visuais e controles de câmera/linha do tempo mais completos.
- Validar funcionamento, aparência, desempenho, toque e exportação em navegador Android real.

**Estado:** protótipo em evolução; não declarar pronto nem profissional antes das validações acima.


## Atualização de sincronização musical — 25/12/2026

- O analisador de áudio passou a usar FFT de 512 pontos e observa a faixa grave para detectar ataques de batida com limiar adaptativo e intervalo mínimo entre eventos.
- A detecção gera um pulso curto que reforça os movimentos do preset de dança; o restante do movimento continua suave e procedural.
- A interface mostra uma estimativa aproximada de BPM após detectar intervalos consistentes e reinicia a análise quando a música do projeto muda.
- **Limite conhecido:** é uma estimativa simples em tempo real, sujeita a falsos positivos/negativos conforme a mixagem. Não substitui análise musical offline nem sincronização semântica/coreografia por letra.


## Atualização da edição de cenas — 25/12/2026

- A lista de cenas agora apresenta uma linha do tempo visual simplificada: ordem, posição acumulada aproximada, duração individual e barra proporcional à duração total do projeto.
- Foram adicionados controles para mover cenas para cima e para baixo sem perder a seleção da cena ativa.
- A linha do tempo é uma visão geral de montagem, não uma timeline profissional com faixas, keyframes ou edição de áudio quadro a quadro.
- A alteração passou por verificações estruturais do código; ainda requer validação de interação e layout em navegador Android.


## Atualização de progresso geral e ergonomia móvel — 25/12/2026

- O relógio e a barra de progresso da prévia agora acumulam o tempo das cenas anteriores e mostram a posição no vídeo inteiro, além do índice da cena atual.
- O cálculo usa a duração individual de cada cena e aceita projetos com duração total superior a 60 minutos, exibindo horas quando necessário.
- Os controles receberam alvos de toque maiores, foco visível para teclado/acessibilidade e ajustes de espaçamento para telas estreitas.
- **Validação pendente:** as mudanças foram aplicadas ao código e registradas no GitHub, mas ainda não foram testadas em navegador Android real. A exportação continua sujeita aos limites de WebM/MediaRecorder do navegador.


## Novos ambientes de cenário — 25/12/2026

- Foram adicionadas duas opções selecionáveis: **Montanhas mágicas**, com cordilheira em camadas, picos nevados, pinheiros e iluminação visual de pôr do sol; e **Vila colorida**, com fachadas, telhados, portas, janelas e árvores.
- O céu e o piso recebem paletas próprias para os novos ambientes.
- A validação de backup foi ampliada para preservar os identificadores desses cenários ao importar projetos.
- **Limite:** os ambientes continuam sendo construídos proceduralmente com geometrias simples; não são cenários cinematográficos com assets de alta qualidade. Ainda precisam de avaliação visual e de desempenho em Android real.


## Criador de cenários por descrição — 25/12/2026

- A interface agora oferece um campo de texto para descrever o ambiente desejado e um comando para criar a cena a partir dessa descrição.
- A primeira versão usa um interpretador local de palavras-chave e composição procedural em Three.js: identifica temas como castelo, cidade, floresta/selva, praia/mar/cachoeira, neve, espaço e vulcão e monta elementos 3D editáveis correspondentes.
- A descrição fica salva dentro da cena e é preservada nos backups. Quando o texto cita um dos animais da biblioteca, o elenco pode ser ajustado automaticamente; pedidos de dança, marcha, aceno ou salto também podem selecionar o movimento correspondente.
- A criação local não exige créditos, chave de API ou conexão com um serviço de IA.
- **Distinção importante:** esta etapa ainda não usa um modelo generativo de IA. É um primeiro motor inteligente baseado em regras e geometrias procedurais; pedidos fora dos temas reconhecidos recebem uma composição genérica. Para interpretar qualquer pedido livre com maior criatividade e produzir cenários realmente únicos, será necessária uma integração futura com um modelo de IA e um serviço de geração/obtenção de assets, com avaliação de custos, privacidade e funcionamento online.
- Foi feita validação sintática do JavaScript principal após a alteração. Isso não substitui o teste visual e funcional em navegador Android real.

## Expansão do criador procedural de cenários — 25/12/2026

- O interpretador passou a compor recursos de forma independente, permitindo combinar castelo, cidade, floresta, neve, vulcão, espaço, ponte, dragão, arco-íris e flores no mesmo pedido, em vez de selecionar somente um tema principal.
- Foram acrescentados elementos específicos para cachoeiras/cascatas, cogumelos e chuva, além de sinônimos em português para ampliar o reconhecimento das descrições.
- A distribuição de detalhes decorativos usa uma sequência pseudoaleatória derivada do texto do pedido, mantendo a mesma composição para a mesma descrição e facilitando a edição/reprodução.
- A sintaxe do JavaScript principal foi validada após a atualização. Ainda não houve teste visual, de usabilidade ou de desempenho em navegador Android real.
- **Limite mantido:** o criador é procedural e baseado em regras; não é um modelo generativo de IA nem cria modelos 3D orgânicos profissionais. A qualidade visual dos ambientes e dos personagens depende de uma etapa futura de assets 3D próprios e testes reais.
- A busca por palavras-chave agora ignora diferenças entre letras acentuadas e não acentuadas, tornando mais tolerantes descrições digitadas rapidamente no celular.
