# Formato de cenário 3D detalhado

O estúdio aceita uma propriedade opcional `sceneSpec` em cada cena de um arquivo `estudio3d-creation`. Ela permite descrever ambientes que não cabem nos presets nem no interpretador simples de palavras-chave.

## Estrutura

```json
{
  "format": "estudio3d-creation",
  "version": 1,
  "name": "Aventura em qualquer lugar",
  "project": {
    "name": "Aventura em qualquer lugar",
    "scenes": [{
      "title": "Interior de uma estação espacial",
      "duration": 15,
      "background": "ai",
      "description": "Uma estação espacial ampla, com janelas para a Terra.",
      "cast": ["Macaquinho"],
      "motion": "wave",
      "sceneSpec": {
        "backgroundColor": "#101b3b",
        "groundColor": "concrete",
        "fogColor": "#263c65",
        "fogNear": 24,
        "fogFar": 85,
        "hemisphereColor": "#b8d7ff",
        "lightColor": "#fff0d0",
        "lightIntensity": 2.4,
        "objects": [
          {"type":"box","x":0,"y":1.5,"z":-8,"width":18,"height":3,"depth":0.5,"color":"#71849d"},
          {"type":"plane","x":0,"y":3,"z":-7.7,"width":9,"height":2,"color":"glass"},
          {"type":"cylinder","x":-5,"y":1,"z":-5,"width":1,"height":2,"depth":1,"color":"gold"},
          {"type":"sphere","x":8,"y":5,"z":-18,"width":4,"height":4,"depth":4,"color":"#4b83d1"}
        ]
      }
    }]
  }
}
```

## Ambiente e iluminação

- `backgroundColor`: cor do céu/fundo.
- `groundColor`: cor do piso base.
- `fogColor`, `fogNear`, `fogFar`: neblina e distância.
- `hemisphereColor`, `lightColor`, `lightIntensity`: tonalidade da luz ambiente e direcional.

Cores podem ser nomes da paleta (`wood`, `grass`, `water`, `stone`, `snow`, `sand`, `glass`, `brick`, `gold`, `leaf`, `earth`, `ice`, `concrete`), números hexadecimais ou strings como `#aabbcc`.

## Objetos disponíveis

Cada objeto usa `type`, posição `x/y/z`, dimensões `width/height/depth`, `color` e rotações opcionais `rotateX/rotateY/rotateZ` em radianos.

Tipos: `box`, `sphere`, `rock`, `cloud`, `tree-crown`, `bush`, `cone`, `mountain`, `tree`, `roof`, `cylinder`, `trunk`, `column`, `torus`, `arch`, `ring`, `plane`, `wall`, `panel`, `capsule`, `person`.

Também há `opacity` (0.05 a 1) e `sides` para cones. Os materiais podem receber `roughness` (0 a 1), `metalness` (0 a 1), `emissive` (cor), `emissiveIntensity` (0 a 3), `wireframe` (booleano) e `flatShading` (booleano). Cada objeto recebe uma cópia do material para que essas opções não alterem outros objetos da cena. Exemplo: `{"type":"sphere","x":0,"y":2,"z":-5,"width":2,"height":2,"depth":2,"color":"#4b83d1","roughness":0.2,"metalness":0.65,"emissive":"#123366","emissiveIntensity":0.35}`. Cada objeto também pode ter `animation`, como texto (`"float"`) ou objeto (`{"type":"sway","amplitude":0.18,"speed":1.4,"axis":"y","phase":0}`). Tipos disponíveis: `float`/`bob` (oscilação de posição), `drift` (deslocamento suave no eixo escolhido), `sway` (inclinação no eixo escolhido), `rotate` (rotação contínua), `orbit` (órbita circular em torno do eixo escolhido) e `pulse` (variação de escala). `amplitude`, `speed`, `axis` (`x`, `y` ou `z`) e `phase` são opcionais; amplitude zero é aceita para deixar o objeto imóvel, e os demais valores são validados e limitados para manter movimentos controlados. As animações usam o relógio da cena e pausam junto com a reprodução. O importador limita cada cena a 180 objetos para proteger a memória do celular.

## Como criar cenários complexos

A descrição em texto continua útil como briefing, mas o modo local não é um modelo de IA que entende livremente qualquer frase. Para um cenário fora dos presets, o ChatGPT pode produzir a estrutura `sceneSpec` com paredes, chão, arquitetura, móveis, vegetação, objetos, cores e iluminação. O estúdio importa e renderiza essa composição sem API, chave ou créditos externos.

## Limitações atuais

O renderizador usa formas geométricas procedurais. Ainda não oferece modelos orgânicos detalhados, texturas fotográficas, materiais PBR completos, interiores com colisão, animação ambiental avançada ou carregamento automático de modelos GLB. Essas capacidades devem ser desenvolvidas separadamente; não se deve confundir uma composição de primitivas com um cenário cinematográfico finalizado.
