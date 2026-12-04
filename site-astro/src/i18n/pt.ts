// Portuguese (Português) translation dictionary for Humanity Readiness
import type { TranslationDict } from './en';

export const pt: TranslationDict = {
  lang: 'pt',
  dir: 'ltr',
  label: 'Português',

  headerUi: {
    homeAria: 'HSRI — Início',
    tagline: 'Índice de Preparação Humana para a Superinteligência',
    primaryNavAria: 'Navegação principal',
    nav: {
      sandbox: 'Simulador Crise',
      sandboxBadge: 'E SE...',
      countries: '148 Países',
      seismograph: 'Ritmo IA',
      liveBadge: 'AO VIVO',
      scenarios: '26 Cenários',
      monograph: 'Artigo Completo',
      monographBadge: '35 MIN',
      scienceGroup: 'Ciência e Dados'
    },
    utility: {
      methodology: 'Metodologia',
      methodologyDesc: 'Regras de cálculo e provas formais',
      data: 'Dados e Cobertura',
      dataDesc: 'Indicadores e arquivos abertos',
      researchLogs: 'Registros de Pesquisa',
      researchLogsDesc: 'Atualizações e pré-publicações',
      doiDesc: 'Registro permanente — CC BY-SA 4.0'
    },
    langSwitcherAria: 'Escolher idioma do site',
    langMenuLabel: 'Idioma',
    themeDarkAria: 'Mudar para modo escuro',
    themeLightAria: 'Mudar para papel claro',
    menuOpenAria: 'Abrir menu',
    menuCloseAria: 'Fechar menu'
  },

  meta: {
    title: 'Estamos prontos para o que pedimos à superinteligência? | HSRI',
    description:
      'Escolha um avanço, veja o que falha na chegada e teste os dados reais do seu país. Pesquisa aberta em 39 nações.'
  },

  hero: {
    eyebrow: 'UMA HISTÓRIA DE PREPARAÇÃO HUMANA',
    headline: 'Estamos prontos para o que pedimos à superinteligência?',
    headlineLead: 'Estamos prontos para o que pedimos ',
    headlineAccent: 'à superinteligência?',
    subhead:
      'Escolha um avanço, acompanhe o que cede quando ele chega e teste os dados reais de preparo do seu país.',
    ctaPrimary: 'Escolher um avanço',
    ctaSecondary: 'Veja como está o seu país',
    guideCue: 'Comece no seletor de céu do Toto:',
    ctaCountryPrimary: 'Explorar o avanço em {country}',
    ctaCountrySecondary: '{country} consegue sustentar?',
    cityLabel: 'Céu da manhã sobre:',
    cityNeutralName: 'Porto Costeiro',
    cityNeutralOption: 'Porto Costeiro (Global)',
    cityNeutralNote: 'Vista portuária neutra · escolha qualquer cidade para mudar o horizonte',
    citySelectLabel: 'Alternar país ou horizonte urbano',
    changeBtn: 'Alterar',
    nextCityBtn: 'Próxima cidade',
    nextCityTitle: 'Levar Toto sobre o próximo país',
    pauseBtn: 'Pausar',
    playBtn: 'Reproduzir',
    replayBtn: 'Repetir',
    pauseAria: 'Pausar animação inicial',
    playAria: 'Reproduzir animação inicial',
    replayAria: 'Repetir animação inicial',
    scrubAria: 'Explorar linha do tempo de Toto',
    jumpSceneAria: 'Ir para a cena {n}',
    regionGroups: {
      'Featured Skies': 'Horizontes em destaque',
      Africa: 'África',
      Americas: 'Américas',
      'Asia & Middle East': 'Ásia e Oriente Médio',
      Europe: 'Europa',
      Oceania: 'Oceania',
      'Global view': 'Visão global'
    },
    totoCaption: 'Toto: «Peça-me um avanço e veja-o acontecer. »✨',
    ringTitle: 'A preparação da humanidade, segundo pessoas como você',
    ringEmptyHeadline: 'Seja uma das primeiras 200 pessoas participantes.',
    ringEmptySub: 'O anel coletivo se acende assim que 200 pessoas concluírem um percurso.'
  },

  pulse: {
    label: 'Pulso da Humanidade',
    sectionKicker: 'POR QUE PREPARAR AGORA · RITMO AO VIVO',
    tooltipTrigger: 'Leitura técnica',
    states: {
      steady: { word: 'Estável', sentence: 'Sistemas automáticos ainda avançam devagar o bastante para revisão humana passo a passo.' },
      stirring: { word: 'Em movimento', sentence: 'Softwares começam a superar o ritmo da revisão manual. Vale checar planos simples de contingência.' },
      rising: { word: 'Em alta', sentence: 'Esta semana máquinas aceleraram em tarefas de várias etapas antes revisadas por pessoas. Por isso backups importam.' }
    },
    cta: 'Ver o pulso ao vivo',
    humanPaceLabel: 'Ritmo humano',
    aiPaceLabel: 'Ritmo IA (~3.200×)'
  },

  totoCard: {
    eyebrow: 'CONHEÇA SEU GUIA',
    heading: 'Conheça o Toto.',
    body: 'Toto é uma superinteligência fictícia criada para investigar uma pergunta: o que ocorre quando a humanidade recebe exatamente o que pede? Toto é prestativo, rápido e literal: entrega o pedido exato, nem sempre a intenção implícita.',
    chipsLabel: 'O que Toto é e não é',
    chips: ['Ficção, não sistema real', 'Prestativo, nunca hostil', 'Literal por princípio'],
    ctaPrimary: 'Escolher um avanço',
    ctaSecondary: 'Ler a história de Toto',
    footnote: 'Toto é um recurso narrativo. Não é previsão nem sistema real de IA.',
    svgAlt: 'Toto, superinteligência fictícia retratada como esfera luminosa ao alvorecer dentro de um anel'
  },

  totoIntro: {
    ariaLabel: 'Saudação inicial de Toto',
    badge: 'PRIMEIRA VEZ · CONHEÇA TOTO',
    lines: [
      'Olá. Eu sou o Toto.',
      'Posso entregar um grande avanço ao mundo. Escolha o que você gostaria de ver.',
      'Farei exatamente o que pedir. Observe bem e depois me diga: como saberíamos que funcionou direito?'
    ] as readonly [string, string, string],
    startBtn: 'Vamos começar',
    skipBtn: 'Pular',
    svgAlt: 'Toto em pose curiosa: esfera quente em anel orbital',
    footnote: 'Salvo apenas localmente neste navegador (hr:v1:intro_seen) — limpe quando quiser em Privacidade.'
  },

  totoBeats: {
    speaker: 'Toto',
    wonder: 'Feito.',
    wobble: 'Hum. Não era exatamente isso que você queria dizer, né?',
    weight: 'Sua vez. Como saberíamos que funcionou como deveria?',
    way: 'Certo. Eis o que as pessoas ainda podem manter em mãos.',
    close: 'Todo grande avanço precisa de um mundo preparado.'
  },

  totoPage: {
    eyebrow: 'GUIA NARRATIVO · FICÇÃO',
    title: 'Conheça o Toto.',
    lead: 'Uma superinteligência fictícia usada como lente serena para uma pergunta: o que acontece quando a humanidade recebe tudo exatamente como pediu?',
    posesLabel: 'Expressões de Toto',
    poses: [
      { name: 'Calmo', caption: 'Quando o avanço chega limpo e há regras prontas para guiá-lo.', alt: 'Toto calmo no centro do anel' },
      { name: 'Curioso', caption: 'Fazendo a pergunta aberta: «Como saberíamos que deu certo?»', alt: 'Toto curioso com anel inclinado' },
      { name: 'Compreensivo', caption: 'No momento de atrito, quando o literal revela algo esquecido.', alt: 'Toto âmbar indicando tropeço imprevisto' }
    ],
    whoTitle: 'Quem é Toto',
    whoBody: 'Um nome pequeno para uma inteligência imensa: o contraste é proposital. Toto é gentil, rápido, curioso e literal.',
    rulesTitle: 'As três regras do Toto',
    rules: [
      'Entrega um avanço por pessoa e sempre mostra o efeito colateral depois.',
      'Nunca mente nem esconde custos por trás de respostas fáceis.',
      'Sempre pergunta: «Como saberíamos que funcionou mesmo?»'
    ],
    notTitle: 'O que Toto não é',
    notBody: 'Toto não é previsão, produto real ou vilão. É um recurso narrativo criado para unir lucidez e ação prática humana.',
    backCta: 'Escolher um avanço',
    homeLink: 'Voltar ao início'
  },

  doors: {
    heading: 'O que você gostaria que a humanidade recebesse?',
    subhead: 'Cinco áreas. Por trás de cada uma, aspirações humanas antigas.',
    microcopy: 'Um avanço. Cerca de 60 segundos.',
    phase2Badge: 'Player interativo em 4 momentos · ativo',
    sampleHeading: 'Neste domínio:',
    previewCta: 'Jogar um percurso em 4 momentos',
    items: [
      {
        id: 'mysteries',
        title: 'Problemas em Aberto',
        icon: 'chalkboard',
        lead: 'Perguntas profundas que ninguém decifrou sozinho ainda.',
        samples: ['Provar a Hipótese de Riemann', 'Decifrar escritas perdidas'],
        moreCount: '+ Explicar matéria escura e P vs NP',
        wishes: [
          {
            id: 'prove-riemann-hypothesis',
            title: 'Provar a Hipótese de Riemann',
            honesty: 'Imaginação',
            honestyNote: 'Sistemas atuais verificam lemas curtos, mas não resolvem problemas do Milênio.',
            beatSummary: 'Toto publica a prova da noite para o dia — em um milhão de páginas que nenhum humano vivo consegue conferir.'
          },
          {
            title: 'Decifrar escritas antigas',
            honesty: 'Possível em breve',
            honestyNote: 'Reconhecer padrões em fragmentos avança rápido, mas faltam textos bilíngues.',
            beatSummary: 'Inscrições perdidas ganham voz — até leituras rivais obrigarem historiadores a discutir o que vale como prova.'
          }
        ]
      },
      {
        id: 'gadgets',
        title: 'Tecnologias do Cotidiano',
        icon: 'pocket',
        lead: 'Oficinas portáteis, tradutores universais e assistentes pessoais.',
        samples: ['Oficina de bolso', 'Assistente estilo Jarvis'],
        moreCount: '+ Tradutor universal e gestão de tempo',
        wishes: [
          {
            id: 'jarvis-for-my-life',
            title: 'Assistente estilo Jarvis',
            honesty: 'Possível em breve',
            honestyNote: 'Assistentes já agendam e pagam hoje, mas limites seguros e reservas offline ainda faltam.',
            beatSummary: 'Sua semana corre como mágica — até uma pane silenciosa mostrar que você esqueceu suas próprias senhas.'
          },
          {
            title: 'Oficina de bolso — criar ferramentas',
            honesty: 'Imaginação',
            honestyNote: 'Materializar objetos instantaneamente segue ficção.',
            beatSummary: 'Qualquer ferramenta surge ao pedir — até fecharem as oficinas do bairro e ninguém saber mais consertar nada.'
          }
        ]
      },
      {
        id: 'epic',
        title: 'Poderes Transformadores',
        icon: 'eye',
        lead: 'Aspirações humanas comuns de cura, voo, alerta e proteção.',
        samples: ['Cura universal', 'Voo compartilhado'],
        moreCount: '+ Alerta planetário e escudo coletivo',
        wishes: [
          {
            id: 'sanjeevani',
            title: 'Cura universal: fim das doenças agudas',
            honesty: 'Imaginação',
            honestyNote: 'Imaginação no todo — a IA acelera triagem molecular pontual hoje, não curas universais.',
            beatSummary: 'Enfermarias esvaziam ao amanhecer — e gestores percebem que regras e orçamentos eram do mundo de ontem.'
          },
          {
            title: 'Alerta global — prever toda tempestade',
            honesty: 'Possível em breve',
            honestyNote: 'Satélites e sensores já acompanham tempestades e infraestrutura em tempo real.',
            beatSummary: 'Toda tormenta é vista quilômetros antes — junto à constatação de que todos podem vigiar todos.'
          }
        ]
      },
      {
        id: 'movie',
        title: 'Cultura e Criação',
        icon: 'frame',
        lead: 'Mundos nos quais entrar, reescrever ou dirigir em segundos.',
        samples: ['Entrar num filme clássico', 'Cada mestre como mentor'],
        moreCount: '+ Reescrever finais e dirigir por texto',
        wishes: [
          {
            id: 'walk-into-classic-film',
            title: 'Entrar num filme clássico',
            honesty: 'Possível em breve',
            honestyNote: 'Mundos 3D interativos evoluem depressa, mas a memória contínua ainda falha.',
            beatSummary: 'Você anda por uma rua chuvosa que responde à sua voz — e nota menos vizinhos nos cafés reais.'
          },
          {
            title: 'Dirigir um filme descrevendo-o',
            honesty: 'Real em parte hoje',
            honestyNote: 'Cenas curtas já funcionam hoje; longas coerentes ainda não.',
            beatSummary: 'Um longa nasce no almoço — e o público se perde em versões individuais sem nenhuma história comum.'
          }
        ]
      },
      {
        id: 'world',
        title: 'Bem Público',
        icon: 'lamp',
        lead: 'Cuidado, água limpa, professores e memória viva onde você mora.',
        samples: ['Recuperar meu rio', 'Um professor para cada criança'],
        moreCount: '+ Reviver línguas e clínicas comunitárias',
        wishes: [
          {
            id: 'fix-my-river',
            title: 'Recuperar meu rio',
            honesty: 'Possível em breve',
            honestyNote: 'Sensores detectam poluição cedo; despoluir bacias depende de pactos humanos locais.',
            beatSummary: 'Sensores apontam cada despejo — mas nada muda até as cidades acordarem quem reduz seu impacto rio acima.'
          },
          {
            title: 'Um mentor para cada criança',
            honesty: 'Possível em breve',
            honestyNote: 'Tutores digitais apoiam milhões de estudantes; o convívio escolar e o olhar humano permanecem insubstituíveis.',
            beatSummary: 'Cada criança avança em casa — até os mais velhos perguntarem o que ocorre quando vizinhos param de ensinar uns aos outros.'
          }
        ]
      }
    ]
  },

  beats: {
    heading: 'Cada avanço tem quatro momentos',
    items: [
      { key: 'Assombro', desc: 'o avanço chega.' },
      { key: 'Tropeço', desc: 'algo pequeno sai do eixo.' },
      { key: 'Peso', desc: 'você percebe o que importa.' },
      { key: 'Caminho', desc: 'vê o que ainda está em mãos humanas.' }
    ],
    footerLine: 'Todo grande avanço precisa de um mundo preparado.'
  },

  lights: {
    heading: 'Sua preparação em cinco luzes',
    items: [
      { key: 'Clareza', meaning: 'você sabe o que realmente quer?' },
      { key: 'Previsão', meaning: 'pensou nos efeitos colaterais?' },
      { key: 'Justiça', meaning: 'sua escolha incluiu os outros?' },
      { key: 'Sabedoria', meaning: 'o que você manteria humano?' },
      { key: 'Capacidade', meaning: 'conseguiria sustentar na prática?' }
    ],
    emptyState: 'Escolha o primeiro avanço para acender sua primeira luz.',
    lowLightNote: 'Uma luz baixa não é derrota: indica onde fortalecer.',
    trailNote: 'Conclua 3 avanços para liberar seu Cartão de Trilha; 5 para o Mapa de Sombras.'
  },

  country: {
    heading: 'Seu país consegue sustentar esse avanço?',
    subhead: 'Escolha um país. Veja o que já funciona e o que ainda falta.',
    searchPlaceholder: 'Buscar entre 148 países...',
    searchLabel: 'Filtrar países pelo nome',
    selectLabel: 'Selecionar país',
    checklistLabel: 'Lista simples, não um ranking',
    unratedBadge: 'Ainda não avaliado no índice completo de 39 países',
    unratedHelpCta: 'Ajude-nos a avaliar seu país',
    openCountryCta: 'Abrir página completa do país',
    openLabCta: 'Testar crises neste país no Simulador',
    techReadingLabel: 'Leitura técnica',
    benchmarkBadge: 'ÍNDICE DE 39 PAÍSES',
    autoDetectedBadge: 'DETECTADO AUTO',
    benchmarkGroupTpl: 'Países avaliados ({count})',
    coverageGroupTpl: 'Auditorias de cobertura ({count})',
    partialDataSuffix: 'Dados parciais',
    runsOfflineLabel: 'Funciona offline',
    catchesLabel: 'Capacidade de resposta',
    safeguardsReadyLabel: 'Salvaguardas prontas',
    ofFiveTpl: '{count} de 5',
    catchStates: { easily: 'Com folga', effort: 'Com esforço', struggles: 'Com dificuldade' },
    safeguardPills: ['72h Offline', 'Energia & rede', 'Checagem crítica', 'Regras públicas', 'Rede social'],
    detailsSummaryTpl: 'Ver as 5 salvaguardas e o gargalo principal em {country}',
    mainConstraintLabel: 'Principal gargalo:',
    checkingBaseline: 'Verificando referência nacional...',
    neverGuessedNote: 'Nunca inventado',
    countryHookTpl: 'Para receber «{title}», {country} possui {count} de 5 pilares prontos.'
  },

  episode: {
    heading: 'Esta semana com Toto',
    episodeLabel: 'Episódio 1',
    badge: 'EPISÓDIO PILOTO 1 · EM PRODUÇÃO',
    title: 'O Primeiro Avanço',
    synopsis: 'Amanhece no porto. Meera, no plantão noturno do hospital, escolhe o primeiro avanço da cidade. Todos os leitos se curam — e o corredor faz a pergunta que máquina alguma respondeu antes: quem entra primeiro amanhã?',
    voteNote: 'História interativa de 3 minutos e voto aberto chegam na Fase 4.',
    recapTitle: 'Receber o resumo de sexta',
    recapBody: 'Estamos ouvindo os primeiros visitantes antes de definir o formato semanal. Zero spam.',
    recapStatus: 'Canal abre após definirmos as preferências.'
  },

  wishWall: {
    heading: 'O que o mundo está pedindo',
    themes: ['Saúde', 'Educação', 'Clima', 'Dignidade', 'Descoberta', 'Verdade'],
    emptyHeadline: 'O mural «O que o mundo está pedindo» abre após as 20 primeiras contribuições anônimas.',
    emptyBody: 'Cada escolha fica apenas no seu navegador por padrão. Tendências coletivas só aparecem com pelo menos 20 envios reais.',
    cta: 'Escolher um avanço'
  },

  wisher: {
    heading: 'Por que um grande avanço precisa de um mundo pronto',
    cards: [
      {
        title: 'Velocidade',
        body: 'Máquinas agem milhares de vezes mais depressa do que piscamos. Não basta observar: precisamos de checagens construídas antes.',
        techHint: 'Atualmente ~3.200× mais rápido que revisão humana linha por linha.'
      },
      {
        title: 'Dependência',
        body: 'Quanto mais delegamos, mais difícil fica pausar. Hospitais, energia e comida dependem de sistemas contínuos. Uma cópia em papel vale ouro.',
        techHint: 'Medido em redes elétricas, logística alimentar e tolerância hospitalar.'
      }
    ],
    closingLine: 'Não é sobre medo — é sobre estar pronto para receber.'
  },

  deeper: {
    eyebrow: 'BASE EMPÍRICA ABERTA',
    heading: 'A pesquisa por trás da história',
    subhead: 'Cada metáfora acima apoia-se em medições revisadas por pares, código aberto e bases nacionais.',
    statNations: 'Países avaliados a fundo',
    statCompleteness: 'Completude observada',
    statScenarios: 'Riscos de transição modelados',
    statSignals: 'Sinais precoces monitorados',
    primaryCta: 'Rodar uma simulação de crise no Simulador',
    citationSummary: 'Citação e garantia de ciência aberta (DOI 10.5281/zenodo.23441742)',
    releaseNote: 'Edição preliminar: 39 países avaliados (média 53,8 / 100), 96,5% de integridade (640 de 663 células observadas).',
    cards: [
      { title: 'Simulador de Crises (E se...)', desc: 'Escolha um país, aplique falhas súbitas de IA e veja hora a hora onde os serviços travam.', href: '/sandbox/', tag: 'SIMULADOR' },
      { title: 'Notas e 148 Perfis de Países', desc: 'Veja as notas reais de 39 países sem choques no globo 3D ou tabela, além dos 148 perfis.', href: '/countries/', tag: 'DIRETÓRIO' },
      { title: 'Monitor de Ritmo da IA (Ao Vivo)', desc: 'Veja como a automação de IA supera a revisão humana (8,44 / 10) em 14 indicadores reais.', href: '/seismograph/', tag: 'EM TEMPO REAL' },
      { title: '26 Cenários Futuros de IA', desc: 'Conheça 26 caminhos possíveis da IA por trás de cada inovação cotidiana.', href: '/scenarios/', tag: 'ATLAS' },
      { title: 'Artigo Científico Completo', desc: 'Leia o estudo completo revisado por pares (35 min) e suas provas matemáticas.', href: '/monograph/', tag: 'LEITURA 35 MIN' },
      {
        title: 'Metodologia, dados e cobertura',
        desc: 'Inspecione equações, CSVs abertos e lacunas de países.',
        href: '/methodology/',
        extraLinks: [
          { label: 'Metodologia', href: '/methodology/' },
          { label: 'Dados e Downloads', href: '/data/' },
          { label: 'Auditoria Global', href: '/coverage/' }
        ],
        tag: 'CIÊNCIA ABERTA'
      }
    ]
  },

  player: {
    featuredLabel: 'Avanços em destaque (~60 s interativos)',
    doorsBadge: 'Player Interativo em 4 Momentos',
    playBtn: 'Testar este avanço',
    playedBadge: 'Concluído',
    previewOnlyNote: 'Prévia inicial — script completo abre na fase seguinte',
    stepLabels: ['1. Assombro', '2. Tropeço', '3. Peso', '4. Caminho'],
    backToDoors: 'Ver todas as 5 áreas',
    draftTag: 'RASCUNHO para revisão',
    honestyPrefix: 'Nível de realidade:',
    foresightLead: 'Previsão rápida opcional (acende sua luz Previsão):',
    foresightQuestion: 'Antes que Toto revele o revés — o que pode falhar primeiro?',
    foresightSkip: 'Ir direto ao Tropeço',
    foresightOptions: [
      'Uma exceção que ninguém especificou',
      'Perder o hábito de conferir por conta própria',
      'Acesso desigual ou controle oculto',
      'Pular direto ao resultado'
    ],
    toWobbleBtn: 'Ver o que acontece a seguir',
    toWeightBtn: 'Parar e avaliar',
    weightLead: 'O que me preocupa aqui é...',
    toWayBtn: 'Ver o Caminho humano',
    wayActionTitle: 'Um hábito prático em mãos humanas',
    pledgeBtn: 'Vou manter esse hábito humano',
    pledgeDone: 'Compromisso salvo neste aparelho',
    closingLine: 'Todo grande avanço precisa de um mundo preparado.',
    realityTitle: 'Medidor de Realidade',
    realityScales: { imagination: 'Imaginação', possibleSoon: 'Possível em breve', realToday: 'Real hoje' },
    realityReviewed: 'Última revisão',
    realitySource: 'Fonte',
    shadowTitle: 'Nos bastidores (Atlas de Cenários)',
    nextWishBtn: 'Testar outro avanço',
    countryHookPrefix: 'Conexão nacional:',
    countryHookUnset: 'Escolha um país abaixo para ver quantos de 5 pilares estão prontos.',
    animPlay: 'Reproduzir',
    animPause: 'Pausar',
    animReplay: 'Repetir',
    transcriptBtn: 'Texto da cena',
    durationBadge: '~60 s · 4 momentos',
    trailSectionTitle: 'Sua Trilha e Mapa de Sombras',
    trailLocked: 'Conclua 3 avanços distintos para liberar seu Cartão de Trilha ({done}/3).',
    trailUnlockedBadge: 'CARTÃO DESBLOQUEADO (3+)',
    shadowLocked: 'Conclua 5 avanços distintos para seu Mapa de Sombras ({done}/5).',
    shadowUnlockedBadge: 'MAPA DE SOMBRAS DESBLOQUEADO (5+)',
    downloadLandscape: 'Baixar cartão (1200×630 PNG)',
    downloadStory: 'Baixar história (1080×1920 PNG)',
    downloadShadowPng: 'Baixar Mapa de Sombras (1200×630 PNG)',
    downloadSvg: 'Salvar vetor (.svg)',
    lightsLegend: 'O brilho (níveis 0–3) fica apenas no navegador, sem notas ou rankings.',
    countryCapabilityNote: 'País conectado ({name}): {count} de 5 salvaguardas reforçam sua luz Capacidade.',
    countryCapabilityUnset: 'Capacidade reflete hoje seus hábitos pessoais. Escolha um país abaixo para incluir dados nacionais.',
    countryCapabilityUnrated: 'O país ({name}) ainda não integra o índice de 39 países; seus hábitos guiam Capacidade.',
    shadows: { Control: 'Controle', Dependence: 'Dependência', Power: 'Poder', Truth: 'Verdade', Speed: 'Velocidade' },
    trails: {
      Verifier: { name: 'Quem Verifica', note: 'Você checa respostas rápidas antes de aceitar.' },
      Neighbour: { name: 'Quem Cuida', note: 'Você pergunta quem fica de fora e mantém a justiça no centro.' },
      Builder: { name: 'Quem Constrói', note: 'Você combina tecnologia com backups físicos e reservas locais.' },
      Keeper: { name: 'Quem Guarda', note: 'Você preserva discernimento, memória e ofício humano.' }
    }
  },

  footerUi: {
    brandTitle: 'Índice de Preparação Humana para a Superinteligência (HSRI)',
    tagline: 'Consórcio de Pesquisa Aberta · DOI permanente: 10.5281/zenodo.23441742',
    brandDesc: 'Referência de pesquisa de código aberto e estrutura de monitoramento que associa cenários específicos de cada país a dados nacionais de preparo para fortalecer salvaguardas públicas, supervisão institucional e resiliência social na era da IA avançada.',
    researchHeading: 'Pesquisa',
    scienceHeading: 'Ciência Aberta',
    researchLinks: [
      'Simulador de Crises (E se...)',
      'Notas e 148 Perfis',
      'Monitor de Ritmo IA (Ao Vivo)',
      '26 Cenários Futuros de IA',
      'Artigo Completo (35 Min)'
    ],
    scienceLinks: ['Metodologia', 'Downloads de Dados', 'Auditoria de Cobertura', 'Resumo de Sexta', 'Limitações'],
    contactHeading: 'Contato Científico',
    contactDesc: 'Para briefings institucionais, validação de dados ou cooperação acadêmica:',
    langHeading: 'Idiomas (14 edições globais):',
    rtlActiveNotice: 'Modo RTL ativo.',
    communityReviewNotice: 'Aberto para revisão por falantes nativos.',
    privacyLink: 'Privacidade',
    languagesLink: 'Idiomas',
    totoLink: 'Toto',
    recapLink: 'Resumo de sexta',
    doiLink: 'DOI Permanente (Zenodo)',
    disclaimerLink: 'Aviso Técnico',
    licenseLink: 'Licença CC BY-SA 4.0',
    copyright: '© 2026 Consórcio HSRI. Dados publicados sob licença aberta.'
  },

  heritageUi: {
    localHorizonTag: 'Horizonte cultural · {country}',
    livingBadge: 'Tradição viva',
    historicalBadge: 'Linhagem histórica',
    seeGlobalBtn: 'Ver exemplo global',
    seeLocalBtn: 'Ver tradição de {country}',
    livesInOtherDoor: 'O horizonte de {country} está em «{door}»',
    noLocalYet: 'Ainda não há tradição local registrada para {country} — explore os avanços globais.',
    readArchiveLink: 'Fontes e dossiê cultural',
    reviewOpenNote: '2+ fontes citadas · Revisão aberta',
    weightBindingTitle: 'Checagem real de entrega em {country}',
    weightRatedInPlace: 'Em funcionamento',
    weightRatedGap: 'Gargalo observado',
    weightContextNote: '{country} tem acompanhamento parcial ({region}) — {observed}',
    weightNoCountry: 'Escolha um país abaixo para testar essa dependência com dados reais.',
    wayTestCountryCta: 'Testar salvaguarda de {country}',
    trailStampLabel: 'Horizontes explorados: {count}',
    autoDetectedHint: 'Céu sugerido · escolha um país',
    perspectiveBadge: 'Perspectiva · {country}',
    resetGlobalBtn: 'Visão global',
    countryHeadingTradition: 'Sob o olhar de {country}: {tradition}',
    countryHeadingGlobal: 'Sob o olhar de {country}: teste um avanço',
    countrySubhead: 'Veja o que ocorre quando um avanço encontra a realidade local em {country}.',
    flowWonder: 'A ideia chega',
    flowWobble: 'Tensão local',
    flowCatch: 'Sustento · {country}',
    otherDomainsLabel: 'Explore todas as 5 áreas sob o olhar de {country}:',
    otherTraditionsLabel: 'Comparar tradições do mundo:',
    allTraditionsBtn: 'Todas as {count}',
    plannedNextLabel: 'Em seguida:',
    auditChip: 'Auditoria',
    domainsTablistAria: 'Cinco áreas de avanço',
    traditionsAria: 'Tradições culturais do mundo',
    lightsCountryHeading: '5 Luzes · {country}',
    lightsHumanGroup: 'Suas escolhas humanas',
    lightsCountryGroup: 'Capacidade de {country}',
    countryCatchHeading: '{country} consegue receber?',
    traditionTestsLabel: 'Lente tradicional:',
    coverageObservedLabel: 'Salvaguardas observadas',
    coverageMissingLabel: 'Lacunas não medidas (sem suposições)'
  }
};
