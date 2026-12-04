// Spanish translation dictionary for Humanity Readiness (Phase 2.5: Avance & Toto pass)
// Calm, natural Spanish without Section 13 technical jargon.
// DRAFT review notes flagged in Phase 2.5 report: "avance" for breakthrough, "participantes", "Mundo preparado".
import type { TranslationDict } from './en';

export const es: TranslationDict = {
  lang: 'es',
  dir: 'ltr',
  label: 'Español',

  headerUi: {
    homeAria: 'HSRI — Inicio',
    tagline: 'Índice de Preparación ante la Superinteligencia Humana',
    primaryNavAria: 'Navegación principal',
    nav: {
      sandbox: 'Simulador de Crisis',
      sandboxBadge: 'QUÉ PASARÍA SI',
      countries: '148 Países',
      seismograph: 'Ritmo IA',
      liveBadge: 'VIVO',
      scenarios: '26 Escenarios',
      monograph: 'Informe Completo',
      monographBadge: '35 MIN',
      scienceGroup: 'Ciencia y Datos'
    },
    utility: {
      methodology: 'Metodología',
      methodologyDesc: 'Reglas de cálculo y pruebas formales',
      data: 'Datos y Cobertura',
      dataDesc: 'Indicadores y descargas abiertas',
      researchLogs: 'Registro Científico',
      researchLogsDesc: 'Actualizaciones y prepublicaciones',
      doiDesc: 'Archivo permanente — CC BY-SA 4.0'
    },
    langSwitcherAria: 'Elegir idioma del sitio',
    langMenuLabel: 'Idioma',
    themeDarkAria: 'Cambiar a modo oscuro',
    themeLightAria: 'Cambiar a papel crema',
    menuOpenAria: 'Abrir navegación',
    menuCloseAria: 'Cerrar navegación'
  },

  meta: {
    title:
      '¿Estamos listos para lo que pedimos a la superinteligencia? | Humanity Superintelligence Readiness Index',
    description:
      'Elige un avance, sigue lo que falla al llegar y pon a prueba los datos reales de tu país. Investigación abierta en 39 países.'
  },

  hero: {
    eyebrow: 'UNA HISTORIA DE PREPARACIÓN HUMANA',
    headline: '¿Estamos listos para lo que pedimos a la superinteligencia?',
    headlineLead: '¿Estamos listos para lo que pedimos a ',
    headlineAccent: 'la superinteligencia?',
    subhead:
      'Elige un avance, sigue lo que falla al llegar y pon a prueba los datos reales de tu país.',
    ctaPrimary: 'Elige un avance',
    ctaSecondary: 'Mira cómo va tu país',
    guideCue: 'Empieza en el cielo de Toto:',
    ctaCountryPrimary: 'Explorar el avance de {country}',
    ctaCountrySecondary: '¿Puede {country} sostenerlo?',
    cityLabel: 'Cielo de llegada sobre:',
    cityNeutralName: 'Puerto Costero',
    cityNeutralOption: 'Puerto Costero (Global)',
    cityNeutralNote: 'Vista portuaria neutral · elige una ciudad para cambiar el horizonte',
    citySelectLabel: 'Cambiar horizonte de país o ciudad',
    changeBtn: 'Cambiar',
    nextCityBtn: 'Siguiente ciudad',
    nextCityTitle: 'Volar con Toto sobre el siguiente país',
    pauseBtn: 'Pausar',
    playBtn: 'Reproducir',
    replayBtn: 'Repetir',
    pauseAria: 'Pausar animación de entrada',
    playAria: 'Reproducir animación de entrada',
    replayAria: 'Repetir animación de entrada',
    scrubAria: 'Explorar línea temporal de llegada de Toto',
    jumpSceneAria: 'Ir a la escena {n}',
    regionGroups: {
      'Featured Skies': 'Horizontes destacados',
      Africa: 'África',
      Americas: 'Américas',
      'Asia & Middle East': 'Asia y Oriente Medio',
      Europe: 'Europa',
      Oceania: 'Oceanía',
      'Global view': 'Vista global'
    },
    totoCaption: 'Toto: «Pídeme un avance y observa cómo se despliega. »✨',
    ringTitle: 'La preparación de la humanidad, según personas como tú',
    ringEmptyHeadline: 'Sé una de las primeras 200 personas participantes.',
    ringEmptySub: 'El pulso colectivo aparecerá aquí cuando 200 personas hayan completado un avance.'
  },

  pulse: {
    label: 'Pulso de la Humanidad',
    sectionKicker: 'POR QUÉ IMPORTA HOY · RITMO EN VIVO',
    tooltipTrigger: 'Lectura técnica',
    states: {
      steady: {
        word: 'Estable',
        sentence:
          'Las herramientas automáticas todavía avanzan despacio para que las personas revisen cada decisión.'
      },
      stirring: {
        word: 'En movimiento',
        sentence:
          'Los sistemas de software empiezan a superar el ritmo de la revisión manual. Conviene revisar planes de respaldo.'
      },
      rising: {
        word: 'En ascenso',
        sentence:
          'Esta semana las máquinas aceleraron en tareas de varios pasos que antes revisaban personas. Por eso importan las verificaciones.'
      }
    },
    cta: 'Ver el pulso en vivo',
    humanPaceLabel: 'Ritmo humano',
    aiPaceLabel: 'Ritmo IA (~3.200×)'
  },

  totoCard: {
    eyebrow: 'CONOCE A TU GUÍA',
    heading: 'Conoce a Toto.',
    body: 'Toto es una superinteligencia ficticia que usamos para explorar una pregunta: ¿qué ocurre cuando la humanidad recibe exactamente lo que pide? Toto es servicial, veloz y muy literal: entrega lo que pides, no siempre lo que querías decir. Juntos pondrán a prueba cada avance.',
    chipsLabel: 'Qué es y qué no es Toto',
    chips: ['Ficción, no un sistema real', 'Servicial, nunca hostil', 'Literal por diseño'],
    ctaPrimary: 'Elige un avance',
    ctaSecondary: 'Leer la historia de Toto',
    footnote:
      'Toto es un recurso narrativo. No es un pronóstico ni representa a ningún sistema de IA real.',
    svgAlt:
      'Toto, superinteligencia ficticia representada como una esfera luminosa del alba dentro de un anillo delgado'
  },

  totoIntro: {
    ariaLabel: 'Saludo inicial de Toto',
    badge: 'PRIMERA VEZ · CONOCE A TOTO',
    lines: [
      'Hola. Soy Toto.',
      'Puedo entregar un avance al mundo. Elige el que prefieras.',
      'Haré exactamente lo que pidas. Observa con atención y dime cómo sabríamos que funcionó.'
    ] as readonly [string, string, string],
    startBtn: 'Empecemos',
    skipBtn: 'Saltar',
    svgAlt: 'Toto en postura curiosa: esfera cálida luminosa dentro de un anillo orbital',
    footnote: 'Guardado localmente en este navegador (hr:v1:intro_seen) — bórralo en Privacidad.'
  },

  totoBeats: {
    speaker: 'Toto',
    wonder: 'Hecho.',
    wobble: 'Mmm. No era exactamente lo que querías decir, ¿verdad?',
    weight: 'Tu turno. ¿Cómo sabríamos que funcionó correctamente?',
    way: 'Bien. Esto es lo que las personas aún pueden hacer.',
    close: 'Todo gran avance necesita un mundo preparado.'
  },

  totoPage: {
    eyebrow: 'GUÍA NARRATIVO · FICCIÓN',
    title: 'Conoce a Toto.',
    lead: 'Una superinteligencia ficticia usada como lente sereno para explorar una pregunta: ¿qué pasa cuando la humanidad recibe exactamente lo que pide?',
    posesLabel: 'Expresiones visuales de Toto',
    poses: [
      {
        name: 'Sereno',
        caption: 'Cuando un avance llega limpio y hay reglas para recibirlo.',
        alt: 'Toto en postura serena: esfera luminosa centrada en un anillo estable'
      },
      {
        name: 'Curioso',
        caption: 'Planteando la pregunta clave: «¿Cómo sabríamos que funcionó?»',
        alt: 'Toto en postura curiosa: anillo orbital inclinado con atención'
      },
      {
        name: 'Disculpándose',
        caption: 'En el Tambaleo, cuando una entrega literal deja ver un detalle olvidado.',
        alt: 'Toto pidiendo disculpas: brillo ámbar suave señalando un tropiezo inesperado'
      }
    ] as readonly [
      { readonly name: string; readonly caption: string; readonly alt: string },
      { readonly name: string; readonly caption: string; readonly alt: string },
      { readonly name: string; readonly caption: string; readonly alt: string }
    ],
    whoTitle: 'Quién es Toto',
    whoBody:
      'Un nombre pequeño para una inteligencia inmensa: ese contraste es la clave. Toto es servicial, veloz, tranquilo, curioso y muy literal.',
    rulesTitle: 'Las tres reglas de Toto',
    rules: [
      'Entrega un avance por persona y siempre muestra el costo después.',
      'Nunca miente ni oculta consecuencias tras promesas cómodas.',
      'Siempre pregunta: «¿Cómo sabríamos que esto funcionó?»'
    ],
    notTitle: 'Qué no es Toto',
    notBody:
      'Toto no es una predicción, ni un sistema real ni un villano. Es una figura narrativa ficticia diseñada para unir lucidez y capacidad de acción humana.',
    backCta: 'Elige un avance',
    homeLink: 'Volver al inicio'
  },

  doors: {
    heading: '¿Qué te gustaría que recibiera la humanidad?',
    subhead: 'Cinco ámbitos. Detrás de cada uno, logros que la humanidad ha soñado durante siglos.',
    microcopy: 'Un avance. Unos 60 segundos.',
    phase2Badge: 'Reproductor interactivo de 4 momentos · activo',
    sampleHeading: 'Dentro de este ámbito:',
    previewCta: 'Jugar un avance de 4 momentos',
    items: [
      {
        id: 'mysteries',
        title: 'Problemas Abiertos',
        icon: 'chalkboard',
        lead: 'Preguntas profundas que nadie ha resuelto en solitario todavía.',
        samples: ['Demostrar la Hipótesis de Riemann', 'Descifrar escrituras antiguas'],
        moreCount: '+ Explicar la materia oscura y P vs NP',
        wishes: [
          {
            id: 'prove-riemann-hypothesis',
            title: 'Demostrar la Hipótesis de Riemann',
            honesty: 'Imaginación',
            honestyNote:
              'La IA actual verifica lemas cortos, pero no resuelve problemas del Milenio completos.',
            beatSummary:
              'Toto publica una demostración de la noche a la mañana, pero ocupa un millón de páginas que nadie vivo puede leer.'
          },
          {
            title: 'Descifrar escrituras antiguas perdidas',
            honesty: 'Posible pronto',
            honestyNote:
              'El reconocimiento de patrones en sellos breves avanza rápido, aunque faltan textos bilingües de referencia.',
            beatSummary:
              'Las inscripciones cobran vida al instante — hasta que distintas lecturas enfrentan a los historiadores sobre qué vale como prueba.'
          }
        ]
      },
      {
        id: 'gadgets',
        title: 'Tecnologías Cotidianas',
        icon: 'pocket',
        lead: 'Fabricación en mano, traductores universales y asistentes personales.',
        samples: ['Taller de bolsillo', 'Asistente estilo Jarvis'],
        moreCount: '+ Traductor universal y control temporal',
        wishes: [
          {
            id: 'jarvis-for-my-life',
            title: 'Asistente estilo Jarvis',
            honesty: 'Posible pronto',
            honestyNote:
              'Ya existen asistentes que reservan, pagan y responden, aunque sus límites confiables aún van detrás.',
            beatSummary:
              'Tu semana fluye como magia — hasta que un fallo silencioso te deja sin recordar ni tus propias contraseñas.'
          },
          {
            title: 'Taller de bolsillo — crear herramientas',
            honesty: 'Imaginación',
            honestyNote:
              'Crear objetos físicos bajo demanda sigue siendo ficción; solo la fabricación digital se acerca al borde.',
            beatSummary:
              'Cualquier herramienta aparece al instante — hasta que cierran los talleres del barrio y nadie sabe reparar nada.'
          }
        ]
      },
      {
        id: 'epic',
        title: 'Poderes Transformadores',
        icon: 'eye',
        lead: 'Aspiraciones humanas de curación, vuelo, alerta temprana y amparo.',
        samples: ['Cura universal (fin de enfermedades agudas)', 'Vuelo compartido'],
        moreCount: '+ Alerta planetaria y escudo común',
        wishes: [
          {
            id: 'sanjeevani',
            title: 'Cura universal: fin de enfermedades agudas',
            honesty: 'Imaginación',
            honestyNote:
              'Imaginación en conjunto — la IA ya apoya el descubrimiento en enfermedades concretas (Posible pronto), no una cura universal.',
            beatSummary:
              'Las salas de hospital se vacían al alba — y luego todos descubren que las reglas de cuidado y presupuesto eran del mundo de ayer.'
          },
          {
            title: 'Alerta temprana planetaria — prever tormentas',
            honesty: 'Posible pronto',
            honestyNote:
              'Satélites y sensores globales ya siguen tormentas e infraestructuras en tiempo real.',
            beatSummary:
              'Cada tormenta se ve a kilómetros de distancia — junto a la certeza de que cualquiera puede observar a los demás.'
          }
        ]
      },
      {
        id: 'movie',
        title: 'Cultura y Creatividad',
        icon: 'frame',
        lead: 'Mundos en los que puedes entrar, reescribir o dirigir en segundos.',
        samples: ['Entrar en un clásico del cine', 'Cada maestro como mi mentor'],
        moreCount: '+ Reescribir finales y dirigir con texto',
        wishes: [
          {
            id: 'walk-into-classic-film',
            title: 'Entrar en un clásico del cine',
            honesty: 'Posible pronto',
            honestyNote:
              'Los mundos 3D interactivos avanzan rápido, pero la memoria coherente a largo plazo sigue siendo frágil.',
            beatSummary:
              'Caminas por una calle bajo la lluvia que responde a tu voz — y notas menos gente en los cafés reales de tu barrio.'
          },
          {
            title: 'Dirigir cine con una frase',
            honesty: 'Real today',
            honestyNote:
              'Las escenas breves ya funcionan en parte hoy; el control cinematográfico de varias horas aún no.',
            beatSummary:
              'Un largometraje se genera al mediodía — y el público se ahoga en millones de versiones sin una historia común.'
          }
        ]
      },
      {
        id: 'world',
        title: 'Bien Público',
        icon: 'lamp',
        lead: 'Cuidado, agua limpia, docentes y memoria compartida donde vives.',
        samples: ['Limpiar mi río', 'Un docente para cada niño'],
        moreCount: '+ Revivir una lengua y clínicas locales',
        wishes: [
          {
            id: 'fix-my-river',
            title: 'Limpiar mi río',
            honesty: 'Posible pronto',
            honestyNote:
              'Los sensores detectan vertidos a tiempo; limpiar la cuenca física exige acuerdos humanos.',
            beatSummary:
              'El sensor marca cada desagüe contaminante — pero nada cambia hasta que los pueblos acuerdan quién reduce su vertido.'
          },
          {
            title: 'Un docente para cada niño',
            honesty: 'Posible pronto',
            honestyNote:
              'Tutores digitales ya apoyan el estudio; el acompañamiento humano y la comunidad escolar siguen siendo esenciales.',
            beatSummary:
              'Cada niño avanza desde casa — hasta que los mayores preguntan qué pasa cuando los vecinos dejan de enseñarse entre sí.'
          }
        ]
      }
    ]
  },

  beats: {
    heading: 'Cada avance tiene cuatro momentos',
    items: [
      { key: 'Asombro', desc: 'llega el avance.' },
      { key: 'Tambaleo', desc: 'algo pequeño sale de lado.' },
      { key: 'Peso', desc: 'notas lo que importa.' },
      { key: 'Camino', desc: 'ves lo que aún podemos hacer.' }
    ],
    footerLine: 'Todo gran avance necesita un mundo preparado.'
  },

  lights: {
    heading: 'Tu preparación, en cinco luces',
    items: [
      { key: 'Claridad', meaning: '¿sabes lo que quieres?' },
      { key: 'Previsión', meaning: '¿pensaste en los efectos secundarios?' },
      { key: 'Equidad', meaning: '¿tu elección incluyó a los demás?' },
      { key: 'Sabiduría', meaning: '¿qué conservarías humano?' },
      { key: 'Capacidad', meaning: '¿podrías usar el avance de verdad?' }
    ],
    emptyState: 'Elige tu primer avance para encender tu primera luz.',
    lowLightNote: 'Una luz tenue no es un fracaso: muestra dónde crecer después.',
    trailNote:
      'Completa 3 avances para desbloquear tu tarjeta de recorrido y 5 para tu Mapa de Sombras.'
  },

  country: {
    heading: '¿Puede tu país recibir el avance?',
    subhead: 'Elige un país. Mira qué ya funciona y qué falta aún.',
    searchPlaceholder: 'Buscar entre 148 países...',
    searchLabel: 'Filtrar países por nombre',
    selectLabel: 'Seleccionar país',
    checklistLabel: 'Lista sencilla, no un ranking',
    unratedBadge: 'Aún sin calificación completa en el índice de 39 países',
    unratedHelpCta: 'Ayúdanos a evaluar tu país',
    openCountryCta: 'Abrir página completa del país',
    openLabCta: 'Probar crisis en el Simulador para este país',
    techReadingLabel: 'Lectura técnica',
    benchmarkBadge: 'ÍNDICE DE 39 PAÍSES',
    autoDetectedBadge: 'DETECTADO AUTO',
    benchmarkGroupTpl: 'Países evaluados ({count})',
    coverageGroupTpl: 'Auditorías de cobertura ({count})',
    partialDataSuffix: 'Datos parciales',
    runsOfflineLabel: 'Autonomía sin red',
    catchesLabel: 'Sostiene el avance',
    safeguardsReadyLabel: 'Salvaguardas listas',
    ofFiveTpl: '{count} de 5',
    catchStates: {
      easily: 'Con soltura',
      effort: 'Con esfuerzo',
      struggles: 'Con dificultad'
    },
    safeguardPills: ['72h sin red', 'Red eléctrica', 'Verificación', 'Reglas claras', 'Red de ingresos'],
    detailsSummaryTpl: 'Ver las 5 salvaguardas y el cuello de botella de {country}',
    mainConstraintLabel: 'Límite principal:',
    checkingBaseline: 'Consultando referencia nacional...',
    neverGuessedNote: 'Nunca estimado sin datos',
    countryHookTpl: 'Para recibir «{title}», {country} tiene listos {count} de 5 pilares.'
  },

  episode: {
    heading: 'Esta semana con Toto',
    episodeLabel: 'Episodio 1',
    badge: 'EPISODIO PILOTO 1 · EN PRODUCCIÓN',
    title: 'El Primer Avance',
    synopsis:
      'Amanece en el puerto. Meera, en el turno de noche del hospital, elige el primer avance de la ciudad. Todas las camas sanan — y el pasillo hace la pregunta que ninguna máquina resolvió: ¿quién pasa primero mañana?',
    voteNote: 'Historia interactiva de 3 minutos y votación abierta en la Fase 4.',
    recapTitle: 'Recibe el resumen del viernes',
    recapBody: 'Escuchamos a los primeros visitantes antes de elegir el formato semanal. Cero spam.',
    recapStatus: 'El canal de envío abrirá cuando definamos las preferencias.'
  },

  wishWall: {
    heading: 'Lo que el mundo está pidiendo',
    themes: ['Salud', 'Aprendizaje', 'Clima', 'Dignidad', 'Asombro', 'Verdad'],
    emptyHeadline: 'Este espacio de «Lo que el mundo está pidiendo» abrirá tras los primeros 20 aportes anónimos compartidos.',
    emptyBody:
      'Cada elección permanece privada en tu navegador por defecto. Los temas colectivos solo aparecen cuando al menos 20 personas reales deciden compartirlos.',
    cta: 'Elige un avance'
  },

  wisher: {
    heading: 'Por qué un gran avance aún necesita un mundo preparado',
    cards: [
      {
        title: 'Velocidad',
        body: 'Las máquinas pueden actuar miles de veces más rápido que un parpadeo. No basta con mirar: hacen falta controles integrados antes de recibir el avance.',
        techHint: 'Actualmente ~3.200× más rápido que la revisión humana línea a línea.'
      },
      {
        title: 'Dependencia',
        body: 'Cuanto más delegamos, más cuesta detenerse. Hospitales, electricidad y alimentos funcionan en sistemas que no se apagan sin más. Un respaldo en papel vale mucho.',
        techHint: 'Medido en redes eléctricas, logística alimentaria y tolerancias hospitalarias.'
      }
    ],
    closingLine: 'No se trata de miedo, sino de estar listos para recibir.'
  },

  deeper: {
    eyebrow: 'BASE EMPÍRICA ABIERTA',
    heading: 'La investigación detrás de la historia',
    subhead:
      'Cada metáfora anterior se apoya en mediciones revisadas por pares, código abierto y datos por país a un toque.',
    statNations: 'Países analizados a fondo',
    statCompleteness: 'Integridad de indicadores observados',
    statScenarios: 'Riesgos de transición modelados',
    statSignals: 'Señales tempranas vigiladas',
    primaryCta: 'Probar una crisis simulada hora por hora',
    citationSummary: 'Cita y garantía de datos abiertos (DOI 10.5281/zenodo.23441742)',
    releaseNote:
      'Edición preliminar: 39 países evaluados (media base 53,8 / 100), 96,5% de integridad de datos (proporción de indicadores observados en 39 países de referencia — 640 de 663 celdas).',
    cards: [
      {
        title: 'Simulador de Crisis (Qué pasaría si)',
        desc: 'Elige un país, activa fallos de IA repentinos y desliza hora por hora para ver qué falla primero.',
        href: '/sandbox/',
        tag: 'SIMULADOR'
      },
      {
        title: 'Puntajes y 148 Perfiles de Países',
        desc: 'Consulta las cifras reales sin crisis simuladas en globo 3D o tabla, más los 148 perfiles nacionales.',
        href: '/countries/',
        tag: 'DIRECTORIO'
      },
      {
        title: 'Rastreador de Ritmo IA',
        desc: 'Observa en vivo qué tan rápido la IA automatizada supera el control humano (8,44 / 10) en 14 señales.',
        href: '/seismograph/',
        tag: 'RASTREADOR EN VIVO'
      },
      {
        title: '26 Escenarios Futuros de IA',
        desc: 'Recorre 26 posibles caminos de cambio detrás de cada avance tecnológico cotidiano.',
        href: '/scenarios/',
        tag: 'BIBLIOTECA DE SOMBRAS'
      },
      {
        title: 'Informe Científico Completo',
        desc: 'Lee el estudio completo de 35 minutos revisado por pares y sus pruebas formales (DOI 10.5281/zenodo.23441742).',
        href: '/monograph/',
        tag: 'LECTURA 35 MIN'
      },
      {
        title: 'Metodología, datos y cobertura',
        desc: 'Consulta fórmulas, descarga CSV abiertos o revisa países aún sin datos completos.',
        href: '/methodology/',
        extraLinks: [
          { label: 'Metodología', href: '/methodology/' },
          { label: 'Datos y Descargas', href: '/data/' },
          { label: 'Auditoría Global', href: '/coverage/' }
        ],
        tag: 'CIENCIA ABIERTA'
      }
    ]
  },

  player: {
    featuredLabel: 'Tres avances destacados (~60 s interactivos)',
    doorsBadge: 'Reproductor Interactivo de 4 Momentos',
    playBtn: 'Explorar este avance',
    playedBadge: 'Completado',
    previewOnlyNote: 'Boceto preliminar — la versión completa abre en la Fase 6',
    stepLabels: ['1. Asombro', '2. Tambaleo', '3. Peso', '4. Camino'],
    backToDoors: 'Ver los 5 ámbitos',
    draftTag: 'BORRADOR pendiente de revisión',
    honestyPrefix: 'Realismo:',
    foresightLead: 'Pregunta rápida opcional (ilumina tu luz de Previsión):',
    foresightQuestion: 'Antes de que Toto muestre el tropiezo, ¿qué podría fallar primero?',
    foresightSkip: 'Ir directo al Tambaleo',
    foresightOptions: [
      'Un caso o regla que nadie especificó',
      'Perder el hábito humano de comprobarlo',
      'Acceso desigual o control oculto',
      'Saltar directo al Tambaleo'
    ],
    toWobbleBtn: 'Ver qué pasa después',
    toWeightBtn: 'Detenerse y sopesar',
    weightLead: 'Lo que me inquieta aquí es...',
    toWayBtn: 'Ver el Camino humano',
    wayActionTitle: 'Un paso humano concreto',
    pledgeBtn: 'Mantendré este hábito humano',
    pledgeDone: 'Hábito guardado en este dispositivo',
    closingLine: 'Todo gran avance necesita un mundo preparado.',
    realityTitle: 'Medidor de Realidad',
    realityScales: {
      imagination: 'Imaginación',
      possibleSoon: 'Posible pronto',
      realToday: 'Real hoy'
    },
    realityReviewed: 'Última revisión',
    realitySource: 'Fuente',
    shadowTitle: 'Detrás de este avance (Atlas de Escenarios)',
    nextWishBtn: 'Probar otro avance',
    countryHookPrefix: 'Conexión nacional:',
    countryHookUnset:
      'Elige tu país abajo para ver cuántas de 5 salvaguardas tiene listas para este avance.',
    animPlay: 'Reproducir',
    animPause: 'Pausar',
    animReplay: 'Repetir',
    transcriptBtn: 'Transcripción visual',
    durationBadge: '~60 s · 4 momentos',
    trailSectionTitle: 'Tu Recorrido y Mapa de Sombras',
    trailLocked:
      'Completa 3 avances distintos para desbloquear tu tarjeta compartible ({done}/3 hechos).',
    trailUnlockedBadge: 'TARJETA DESBLOQUEADA (3+ AVANCES)',
    shadowLocked:
      'Completa 5 avances distintos para desbloquear tu Mapa de Sombras ({done}/5 hechos).',
    shadowUnlockedBadge: 'MAPA DE SOMBRAS DESBLOQUEADO (5+ AVANCES)',
    downloadLandscape: 'Descargar tarjeta (1200×630 PNG)',
    downloadStory: 'Descargar historia móvil (1080×1920 PNG)',
    downloadShadowPng: 'Descargar Mapa de Sombras (1200×630 PNG)',
    downloadSvg: 'Guardar vector (.svg)',
    lightsLegend: 'El brillo (niveles 0–3) vive solo en tu navegador, sin puntuaciones numéricas.',
    countryCapabilityNote:
      'País conectado ({name}): aporta {count} de 5 salvaguardas a tu luz de Capacidad.',
    countryCapabilityUnset:
      'Capacidad refleja ahora tus hábitos humanos. Elige un país abajo para sumar datos reales nacionales.',
    countryCapabilityUnrated:
      'Tu país seleccionado ({name}) aún no figura en el índice completo de 39 países; tus hábitos humanos guían Capacidad.',
    shadows: {
      Control: 'Control',
      Dependence: 'Dependencia',
      Power: 'Poder',
      Truth: 'Verdad',
      Speed: 'Velocidad'
    },
    trails: {
      Verifier: {
        name: 'Quien Verifica',
        note: 'Pides comprobar respuestas veloces antes de darlas por ciertas.'
      },
      Neighbour: {
        name: 'Quien Cuida',
        note: 'Preguntas quién queda atrás primero y proteges reglas justas para todos.'
      },
      Builder: {
        name: 'Quien Construye',
        note: 'Acompañas grandes herramientas con respaldos físicos y resiliencia local.'
      },
      Keeper: {
        name: 'Quien Conserva',
        note: 'Mantienes vivos el criterio, la memoria y los oficios humanos.'
      }
    }
  },

  footerUi: {
    brandTitle: 'Índice de Preparación ante la Superinteligencia (HSRI)',
    tagline: 'Consorcio de Investigación Abierta · DOI permanente: 10.5281/zenodo.23441742',
    brandDesc:
      'Referencia de investigación de código abierto y marco de seguimiento que combina escenarios específicos por país con datos nacionales de preparación para fortalecer las salvaguardias públicas, la supervisión institucional y la resiliencia social en la era de la IA avanzada.',
    researchHeading: 'Investigación',
    scienceHeading: 'Ciencia Abierta y Control',
    researchLinks: [
      'Simulador de Crisis (Qué pasaría si)',
      'Puntajes y 148 Perfiles',
      'Rastreador de Ritmo IA (En vivo)',
      '26 Escenarios Futuros de IA',
      'Informe Completo (35 Min)'
    ],
    scienceLinks: [
      'Metodología Científica',
      'Descargas de Datos',
      'Auditoría de Cobertura',
      'Resumen del viernes',
      'Limitaciones y Aviso'
    ],
    contactHeading: 'Consultas de Investigación',
    contactDesc: 'Para sesiones institucionales, validación de datos o colaboración académica:',
    langHeading: 'Idiomas (14 ediciones globales):',
    rtlActiveNotice: 'Modo RTL activo.',
    communityReviewNotice: 'Abierto a revisión nativa comunitaria.',
    privacyLink: 'Privacidad',
    languagesLink: 'Idiomas',
    totoLink: 'Toto',
    recapLink: 'Resumen del viernes',
    doiLink: 'DOI Permanente (Zenodo)',
    disclaimerLink: 'Aviso Actuarial',
    licenseLink: 'Licencia CC BY-SA 4.0',
    copyright: '© 2026 Consorcio HSRI. Conjuntos empíricos publicados bajo licencia abierta.'
  },

  heritageUi: {
    localHorizonTag: 'Horizonte cultural · {country}',
    livingBadge: 'Tradición viva',
    historicalBadge: 'Linaje histórico',
    seeGlobalBtn: 'Ver avance global',
    seeLocalBtn: 'Ver tradición de {country}',
    livesInOtherDoor: 'El horizonte de {country} vive en {door}',
    noLocalYet: 'Aún no hay tradición añadida para {country} — explora los avances globales.',
    readArchiveLink: 'Fuentes y contexto cultural',
    reviewOpenNote: '2+ fuentes citadas · Revisión abierta',
    weightBindingTitle: 'Chequeo real de entrega para {country}',
    weightRatedInPlace: 'En marcha',
    weightRatedGap: 'Punto frágil observado',
    weightContextNote: '{country} tiene seguimiento parcial ({region}) — {observed}',
    weightNoCountry: 'Elige un país abajo para contrastar esta dependencia con datos reales.',
    wayTestCountryCta: 'Probar esta salvaguarda en {country}',
    trailStampLabel: 'Horizontes culturales explorados: {count}',
    autoDetectedHint: 'Cielo sugerido · elige cualquier país',
    perspectiveBadge: 'Perspectiva · {country}',
    resetGlobalBtn: 'Vista global',
    countryHeadingTradition: 'Desde {country}: {tradition}',
    countryHeadingGlobal: 'Desde {country}: pon a prueba un avance',
    countrySubhead: 'Observa qué ocurre cuando un avance se cruza con la realidad local en {country}.',
    flowWonder: 'Llega el sueño',
    flowWobble: 'Tensión local',
    flowCatch: 'Sostén · {country}',
    otherDomainsLabel: 'Explora los 5 ámbitos desde la perspectiva de {country}:',
    otherTraditionsLabel: 'Comparar tradiciones del mundo:',
    allTraditionsBtn: 'Las {count}',
    plannedNextLabel: 'Próximamente:',
    auditChip: 'Auditoría',
    domainsTablistAria: 'Cinco ámbitos de avance',
    traditionsAria: 'Tradiciones culturales del mundo',
    lightsCountryHeading: '5 Luces de Preparación · {country}',
    lightsHumanGroup: 'Tus decisiones humanas',
    lightsCountryGroup: 'Capacidad de {country}',
    countryCatchHeading: '¿Puede {country} sostener el avance?',
    traditionTestsLabel: 'Lente tradicional:',
    coverageObservedLabel: 'Indicadores observados',
    coverageMissingLabel: 'Brechas sin medir (sin suposiciones)'
  }
};
