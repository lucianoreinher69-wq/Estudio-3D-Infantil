# Estúdio 3D Infantil — Plano de produto e padrão profissional

## Visão do produto

O Estúdio 3D Infantil será uma aplicação web de criação audiovisual, utilizável em celular e computador, para produzir muitos desenhos musicais, histórias e vídeos educativos. Cada vídeo será um projeto independente dentro do mesmo estúdio. A música “Brincadeira de Letras” é somente um projeto inicial de teste, não um limite do produto.

O objetivo é oferecer um fluxo de produção consistente: criar projeto → escolher formato e qualidade → montar cenas → selecionar personagens e cenários → dirigir movimentos e expressões → sincronizar áudio → pré-visualizar → validar → exportar.

## Princípios inegociáveis de qualidade

1. Não apresentar modelos provisórios como personagens finais. Cada personagem precisa de silhueta própria, proporções coerentes, materiais, olhos, boca, acessórios e animações reconhecíveis.
2. Enquadramento seguro: corpo inteiro, pés, orelhas, caudas e acessórios dentro da área útil; margem de segurança para cortes em 16:9, 9:16 e 1:1.
3. A câmera não pode cortar personagens automaticamente. Deve haver enquadramento de grupo, foco em personagem, distância focal/zoom controlados e prévia de áreas seguras.
4. Movimento contínuo e intencional: evitar tremores, teletransporte, atravessamento do chão, membros soltos e ciclos mecânicos óbvios.
5. Áudio sincronizado: música, voz, efeitos e eventos devem compartilhar uma linha do tempo; exportação deve manter duração, início e fim corretos.
6. Salvamento confiável: autosave com indicador, recuperação após fechar/reabrir, cópia de segurança/exportação do projeto e confirmação antes de excluir.
7. Desempenho adaptativo: detectar recursos do aparelho, ajustar resolução de prévia, sombras e quantidade de efeitos sem degradar silenciosamente o arquivo final.
8. Interface em português claro, responsiva, com controles grandes para toque e sem depender de mouse.
9. Nunca prometer MP4, renderização em nuvem ou recursos de IA que não tenham sido implementados e testados.
10. Preservar projetos e compatibilidade ao atualizar o estúdio; migrações de dados precisam ser versionadas.

## Estrutura principal da aplicação

### 1. Início / biblioteca de projetos
- Criar projeto, abrir, renomear, duplicar, arquivar e excluir com confirmação.
- Cartões com título, miniatura, data da última edição, duração, proporção e quantidade de cenas.
- Busca, ordenação por recente/nome e filtros.
- Modelos de projeto opcionais: música infantil, história curta, clipe educativo e apresentação de personagem.
- Estado vazio com orientação simples para começar.

### 2. Configuração do projeto
- Nome, descrição, proporção (16:9 horizontal, 9:16 vertical, 1:1 quadrado), resolução e taxa de quadros.
- Área segura para títulos e personagens.
- Configurações de áudio e duração.
- Presets de saída identificados como prévia ou qualidade final.

### 3. Editor de cenas
- Linha do tempo com cenas reordenáveis, duração, transições e miniaturas.
- Adicionar, duplicar, renomear e excluir cenas.
- Cada cena armazena cenário, elenco, posições, ações, câmera, luz, falas e efeitos.
- Pré-visualizar cena isolada ou projeto inteiro.
- Avisos de cena vazia, áudio ausente, personagem fora do quadro ou duração incompatível.

### 4. Palco 3D e câmera
- Visualização 3D com controles de enquadramento, pan, zoom e câmera de palco.
- Câmeras predefinidas: plano geral, plano médio, close e acompanhamento suave.
- Composição automática do grupo com margem de segurança.
- Guias de proporção e safe areas.
- Iluminação coerente, sombras suaves e materiais consistentes.
- O palco deve manter proporção correta em telas pequenas e grandes.

### 5. Biblioteca de personagens
- Categorias: animais da fazenda, animais selvagens, animais aquáticos, aves, personagens infantis, mascotes e personagens fantásticos.
- Busca e filtros por categoria.
- Ficha de cada personagem: nome, descrição, escala, cores, personalidade, rig e ações compatíveis.
- Variações visuais sem perder a identidade: roupas, chapéus, acessórios e paletas.
- Expressões: alegria, surpresa, tristeza, curiosidade, sono e fala.
- Ações: respirar, piscar, acenar, andar, correr, pular, dançar, apontar, sentar e interagir.
- Biblioteca extensível por pacotes de assets; novos itens não podem exigir reconstruir o editor.

### 6. Cenários e objetos
- Biblioteca por tema: fazenda, celeiro, floresta, praia, escola, cidade, quarto, parque, fundo musical e espaço.
- Elementos posicionáveis: árvores, flores, brinquedos, móveis, placas e instrumentos.
- Camadas de fundo, meio e primeiro plano para profundidade.
- Variações de iluminação e horário.
- Objetos devem respeitar escala, colisão visual e composição.

### 7. Animação e direção
- Linha do tempo por personagem e por objeto.
- Ações com início, fim, duração, repetição e transição suave.
- Animações combináveis com limites para evitar poses impossíveis.
- Marcadores de batida e eventos musicais para sincronizar dança e gestos.
- Controles simples para iniciantes e painel avançado opcional.
- Biblioteca de movimentos reutilizáveis e possibilidade de salvar sequências favoritas.

### 8. Áudio
- Importar áudio do aparelho e suportar formatos realmente aceitos pelo navegador.
- Faixas separadas para música, voz, efeitos e ambiente.
- Cortar, mover, ajustar volume e aplicar fade-in/fade-out.
- Forma de onda e marcadores de batida quando tecnicamente disponíveis.
- Pré-escuta e sincronização com a linha do tempo.
- Avisos quando a duração do áudio exceder ou ficar aquém do vídeo.

### 9. Texto e legendas
- Títulos, letras de música e legendas com fontes legíveis.
- Controles de tamanho, alinhamento, cor, contorno e fundo.
- Animações de entrada e saída discretas.
- Proteção de área segura e verificação de contraste.

### 10. Exportação e entrega
- Verificação prévia do projeto antes de exportar.
- Escolha de proporção, resolução e FPS conforme suporte real do aparelho.
- Barra de progresso, estimativa honesta e opção de cancelar.
- Nome de arquivo configurável e confirmação de salvamento.
- WebM quando suportado; MP4 somente por caminho tecnicamente implementado e validado.
- Exportar também um pacote/arquivo de projeto com cenas e referências de mídia para backup.
- Não depender de GitHub Actions nem de créditos de geração pagos para o fluxo básico local.

## Arquitetura técnica proposta

- Aplicação web modular; interface separada do motor 3D, do modelo de projeto e dos serviços de mídia.
- Three.js para palco e renderização 3D, com versão fixada e carregamento controlado.
- Modelo de projeto JSON versionado, com identificadores estáveis para cenas, assets e faixas.
- IndexedDB para projetos e arquivos de mídia locais; localStorage somente para preferências pequenas.
- Camada de assets com metadados, miniaturas, licença/origem e carregamento sob demanda.
- Web Workers quando úteis para tarefas que não devem bloquear a interface.
- Renderização e exportação isoladas em módulo próprio, com detecção de codecs e fallback explícito.
- Persistência transacional, tratamento de quota cheia, recuperação de falhas e exportação de backup.
- Nenhum segredo, token ou chave privada no código publicado.

## Segurança, privacidade e custos

- Mídias importadas permanecem no aparelho por padrão; explicar claramente quando houver qualquer envio externo.
- Sem conta obrigatória para o modo local inicial.
- Não incluir analytics invasivo, anúncios ou upload automático.
- Usar bibliotecas e assets com licenças compatíveis; manter créditos e inventário de origem.
- O estúdio básico não deve exigir créditos de IA. Recursos generativos futuros, se existirem, serão opcionais e terão custo e limites informados antes do uso.

## Critérios de aceitação antes de chamar uma versão de profissional

- Criar, salvar, fechar e reabrir pelo menos três projetos sem perda de dados.
- Duplicar projeto e cena sem compartilhar alterações indevidas.
- Importar áudio, reproduzir, pausar e manter sincronização.
- Renderizar todos os formatos de prévia com personagens inteiros e área segura.
- Testar em Android Chrome em aparelho de recursos modestos e em desktop.
- Verificar rotação da tela, redimensionamento, interrupção do navegador e falta de espaço.
- Testar exportação real, áudio incluído, duração correta e arquivo reproduzível.
- Testar erros de codec, armazenamento cheio e mídia inválida com mensagens claras.
- Não liberar como versão estável enquanto houver falhas críticas de salvamento, enquadramento ou exportação.

## Plano de construção por etapas

### Fase 1 — Fundação confiável
Auditar o protótipo atual; corrigir persistência e troca de projetos; separar dados de interface; criar modelo versionado; adicionar autosave, backup e restauração; melhorar navegação móvel.

### Fase 2 — Editor visual
Construir biblioteca navegável, inspetor de propriedades, controles de câmera, enquadramento seguro, cenários e objetos com organização consistente.

### Fase 3 — Personagens de qualidade
Substituir formas genéricas por modelos 3D autorais e coerentes, com identidade visual, rig, expressões e ações. Validar cada personagem em close e plano geral.

### Fase 4 — Linha do tempo e animação
Adicionar faixas de cena, personagem, câmera e áudio; keyframes e ações predefinidas; transições e sincronização musical.

### Fase 5 — Renderização e exportação
Criar pipeline de exportação testado em dispositivos reais, com perfis de qualidade e relatório de compatibilidade.

### Fase 6 — Conteúdo expansível
Adicionar pacotes de animais, personagens, cenários, roupas, objetos e movimentos, com catálogo e metadados.

## Regra de trabalho

Cada etapa deve resultar em uma entrega verificável, com testes e notas de versão. Não mascarar limitações com botões falsos ou opções que ainda não funcionam. Priorizar estabilidade, enquadramento, qualidade visual e facilidade de uso antes de acrescentar dezenas de recursos.


## Fluxo gratuito de criação assistida pelo ChatGPT

O estúdio aceita projetos no formato JSON `estudio3d-creation`. O ChatGPT pode preparar o arquivo de criação nesta conversa, sem chave de API, e o usuário o importa pelo botão **Importar criação / backup**. O botão **Baixar modelo IA** fornece um exemplo editável da estrutura.

Formato mínimo:

```json
{
  "format": "estudio3d-creation",
  "version": 1,
  "name": "Aventura dos animais",
  "project": {
    "name": "Aventura dos animais",
    "scenes": [
      {
        "title": "Abertura",
        "duration": 12,
        "background": "ai",
        "description": "Clareira ensolarada, flores e árvores coloridas",
        "cast": ["Macaquinho", "Patinho"],
        "motion": "wave",
        "caption": "Vamos começar!"
      }
    ]
  }
}
```

Campos aceitos por cena:
- `title`: título da cena (até 60 caracteres).
- `duration`: duração em segundos (2 a 180).
- `background`: `barn`, `forest`, `beach`, `school`, `space`, `mountains`, `village` ou `ai`.
- `description`: descrição usada como prompt do cenário procedural quando o fundo é `ai`.
- `cast`: nomes dos animais existentes na biblioteca.
- `motion`: `dance`, `march`, `wave`, `bounce` ou `sway`.
- `caption`: legenda opcional (até 90 caracteres).

Este fluxo não chama um modelo externo nem gera automaticamente malhas 3D profissionais. O ChatGPT faz o planejamento e a composição do JSON nesta conversa; o estúdio converte os dados para os recursos procedurais disponíveis. Imagens, modelos rigados e renderização avançada continuam sendo etapas futuras e devem usar recursos gratuitos ou ser claramente identificados como dependentes de serviço externo.
