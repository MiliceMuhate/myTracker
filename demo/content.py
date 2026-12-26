"""Conteúdo fictício do modo demo: registos, PDF e respostas "da IA"."""

STUDIES = [
    {
        "title": "Estruturas de Dados",
        "description": "Escolher a estrutura certa e justificar a escolha pela complexidade.",
        "status": "estudando",
        "progress": 45,
        "start_date": "2026-01-12",
        "chapters": [
            {"id": "c1", "title": "Listas e pilhas"},
            {"id": "c2", "title": "Árvores de pesquisa"},
            {"id": "c3", "title": "Tabelas de dispersão"},
        ],
        "notes": [
            {
                "id": "n1", "chapterId": "c3", "type": "resumo", "createdAt": "2026-02-02T10:00:00Z",
                "content": "A função de dispersão transforma a chave num índice. O acesso é O(1) em média, "
                           "mas degrada para O(n) se muitas chaves caírem no mesmo balde.",
            },
            {
                "id": "n2", "chapterId": "c3", "type": "dúvida", "createdAt": "2026-02-03T10:00:00Z",
                "content": "Porque é que o redimensionamento duplica a capacidade em vez de somar um valor fixo?",
            },
        ],
        "resources": [
            {"title": "Documentação do dict em Python", "type": "documentação", "url": "https://docs.python.org/3/"},
        ],
    },
    {
        "title": "Redes de Computadores", "description": "Do cabo ao HTTP.",
        "status": "estudando", "progress": 20,
        "chapters": [{"id": "r1", "title": "Modelo TCP/IP"}],
    },
    {"title": "Inglês técnico", "status": "pausado", "progress": 60},
]

PROJECTS = [
    {
        "title": "API de reservas", "description": "Reservas de salas com verificação de conflitos.",
        "status": "em_andamento", "progress": 65, "tech_stack": ["FastAPI", "PostgreSQL", "Docker"],
    },
    {
        "title": "Leitor de RSS", "description": "Agregador de notícias minimalista.",
        "status": "concluido", "progress": 100, "tech_stack": ["Vue", "Node.js"],
    },
    {"title": "Bot de lembretes", "status": "nao_iniciado", "tech_stack": ["Python"]},
]

BOOKS = [
    {
        "title": "Estruturas de Dados na Prática", "author": "Autor Fictício", "genre": "Informática",
        "emoji": "📘", "status": "lendo", "current_page": 2,
        "learning_goal": "Saber escolher entre lista, árvore e tabela de dispersão",
    },
    {
        "title": "Os Maias", "author": "Eça de Queirós", "genre": "Romance", "emoji": "📖",
        "status": "lido", "rating": 5, "current_page": 720, "total_pages": 720,
    },
    {
        "title": "Terra Sonâmbula", "author": "Mia Couto", "genre": "Romance", "emoji": "🌍",
        "status": "quero_ler", "total_pages": 224,
    },
]

QUOTES = [{"text": "Não basta ler: é preciso conseguir explicar.", "author": "Modo demo"}]

TODOS = [
    {
        "title": "API de reservas — próxima versão",
        "items": [
            {"id": "t1", "text": "Escrever testes de conflito", "done": True, "createdAt": "2026-02-01T09:00:00Z"},
            {"id": "t2", "text": "Documentar endpoints", "done": False, "createdAt": "2026-02-01T09:01:00Z"},
        ],
    },
    {
        "title": "Esta semana",
        "items": [
            {"id": "t3", "text": "Rever o capítulo 3", "done": False, "createdAt": "2026-02-01T09:02:00Z"},
        ],
    },
]

# ---------- PDF ----------

PDF_PAGES = [
    ("Capítulo 3 — Tabelas de dispersão", [
        "Uma tabela de dispersão guarda pares chave-valor num vetor.",
        "Uma função de dispersão transforma cada chave num índice desse vetor,",
        "e é nesse índice — o balde — que o valor fica guardado.",
        "",
        "Para procurar uma chave não é preciso percorrer os elementos:",
        "calcula-se o índice e vai-se diretamente ao balde. É por isso que",
        "a pesquisa, a inserção e a remoção custam, em média, tempo constante.",
        "",
        "Compara com as alternativas: numa lista a pesquisa é linear, e numa",
        "árvore de pesquisa equilibrada é logarítmica. O preço a pagar é a",
        "ordem: uma tabela de dispersão não mantém as chaves ordenadas.",
    ]),
    ("3.1 — Colisões", [
        "Há mais chaves possíveis do que baldes, por isso duas chaves",
        "diferentes podem calhar no mesmo índice. Chama-se a isso colisão.",
        "",
        "No encadeamento, cada balde guarda uma pequena lista com todos os",
        "pares que lá caíram. No endereçamento aberto, procura-se outro",
        "balde livre segundo uma regra fixa.",
        "",
        "Se todas as chaves caírem no mesmo balde, a tabela comporta-se como",
        "uma lista e a pesquisa passa a custar tempo linear.",
    ]),
    ("3.2 — Fator de carga", [
        "O fator de carga é o número de elementos a dividir pelo número de",
        "baldes. Quanto maior for, mais prováveis são as colisões.",
        "",
        "Quando ultrapassa um limite, cria-se um vetor maior e os elementos",
        "são redistribuídos. Duplicar a capacidade torna esta operação cara",
        "mas rara: em média, cada inserção continua a custar tempo constante.",
    ]),
]


def build_pdf(pages) -> bytes:
    """PDF mínimo escrito à mão (fontes padrão), para não trazer uma
    dependência só para a demo."""
    def text(s: str) -> bytes:
        return s.encode("cp1252").replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")

    font = b"<< /Type /Font /Subtype /Type1 /BaseFont /%s /Encoding /WinAnsiEncoding >>"
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Count %d /Kids [%s] >>"
        % (len(pages), b" ".join(b"%d 0 R" % (5 + 2 * i) for i in range(len(pages)))),
        font % b"Helvetica-Bold",
        font % b"Helvetica",
    ]
    for i, (title, lines) in enumerate(pages):
        body = b"BT /F1 20 Tf 60 700 Td (%s) Tj /F2 13 Tf 0 -44 Td 21 TL\n" % text(title)
        body += b"".join(b"(%s) Tj T*\n" % text(line) for line in lines) + b"ET"
        objects.append(
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 560 780] /Contents %d 0 R "
            b"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>" % (6 + 2 * i)
        )
        objects.append(b"<< /Length %d >>\nstream\n%s\nendstream" % (len(body), body))

    out, offsets = bytearray(b"%PDF-1.4\n"), []
    for number, obj in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (number, obj)
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    out += b"trailer << /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF" % (len(objects) + 1, xref)
    return bytes(out)


# ---------- Tutor ----------
# Respeitam a mesma disciplina de blocos que é exigida ao modelo real
# (validate_composition): um bloco de ensino e uma pergunta no fim.

TUTOR_HISTORY = (
    "Porque é que a pesquisa é tão rápida?",
    [
        {
            "tipo": "analogia",
            "texto": "Pensa num bengaleiro: o número da senha diz logo em que cabide está o casaco. "
                     "Ninguém percorre a fila toda — vai-se diretamente ao sítio.",
        },
        {"tipo": "citacao", "page": 1, "excerto": "calcula-se o índice e vai-se diretamente ao balde"},
        {
            "tipo": "quiz",
            "pergunta": "O que faz a função de dispersão?",
            "opcoes": ["Ordena as chaves", "Transforma a chave num índice", "Comprime os valores"],
            "correta": 1,
        },
    ],
)

TUTOR_REPLIES = [
    (("colis", "mesmo balde", "encadeamento"), [
        {
            "tipo": "escada",
            "itens": [
                {"chave": "Causa", "valor": "Há mais chaves possíveis do que baldes."},
                {"chave": "Colisão", "valor": "Duas chaves diferentes dão o mesmo índice."},
                {"chave": "Solução", "valor": "O balde guarda uma lista, ou procura-se outro balde livre."},
            ],
        },
        {"tipo": "referencias", "itens": [{"page": 2, "titulo": "Colisões"}]},
        {
            "tipo": "pergunta", "estilo": "aberta",
            "texto": "Se todas as chaves caírem no mesmo balde, quanto passa a custar uma pesquisa? Porquê?",
            "dica": "Que estrutura tens dentro desse balde?",
        },
    ]),
    (("exemplo", "código", "codigo"), [
        {
            "tipo": "codigo", "linguagem": "python",
            "fonte": "idades = {}\nidades['Ana'] = 31   # hash('Ana') -> balde\nprint(idades['Ana'])  # vai direto ao balde",
        },
        {
            "tipo": "pergunta", "estilo": "aberta",
            "texto": "O que teria de fazer uma lista de pares para responder à mesma pesquisa?",
        },
    ]),
]

TUTOR_DEFAULT = [
    {
        "tipo": "resumo",
        "texto": "Estás no modo demo: esta resposta foi escrita à mão, não veio da IA. Com uma chave configurada, "
                 "o tutor responde a partir da página aberta. Experimenta perguntar por «colisões» ou pedir um «exemplo».",
    },
    {
        "tipo": "pergunta", "estilo": "aberta",
        "texto": "Por palavras tuas: porque é que uma tabela de dispersão não precisa de percorrer os elementos?",
    },
]

TUTOR_CLOSING = [
    {
        "tipo": "resumo",
        "texto": "Viste como a função de dispersão leva diretamente ao balde e o que acontece quando há colisões.",
    },
    {"tipo": "pergunta", "estilo": "aberta", "texto": "Em duas frases, o que levas daqui?"},
]

# ---------- Jogo de memória ----------


def _flash(front, back, why):
    return {"tipo": "flashcard", "frente": front, "verso": back, "opcoes": [], "correta": -1, "explicacao": why}


def _choice(front, options, correct, why):
    return {
        "tipo": "escolha_multipla", "frente": front, "verso": options[correct],
        "opcoes": options, "correta": correct, "explicacao": why,
    }


CARDS = [
    _choice(
        "Qual é o custo médio de pesquisar numa tabela de dispersão?",
        ["O(1)", "O(log n)", "O(n)", "O(n log n)"], 0,
        "O índice calcula-se a partir da chave, sem percorrer os elementos. O(log n) é o custo de uma árvore equilibrada.",
    ),
    _choice(
        "O que é uma colisão?",
        ["Duas chaves com o mesmo índice", "Duas chaves iguais", "Um balde vazio", "Um vetor sem espaço"], 0,
        "Chaves diferentes podem dar o mesmo índice. Uma chave repetida apenas substitui o valor.",
    ),
    _choice(
        "O que mede o fator de carga?",
        ["Elementos por balde", "Colisões por segundo", "Memória por chave", "Tempo por pesquisa"], 0,
        "É o número de elementos a dividir pelo número de baldes.",
    ),
    _choice(
        "Quando é preferível uma árvore de pesquisa equilibrada?",
        ["Quando preciso das chaves ordenadas", "Quando há poucos dados", "Quando as chaves são texto", "Nunca"], 0,
        "A tabela de dispersão é mais rápida em média, mas não mantém a ordem.",
    ),
    _flash("O que faz uma função de dispersão?", "Transforma uma chave num índice do vetor.",
           "É o que permite ir diretamente ao balde."),
    _flash("Como funciona o encadeamento?", "Cada balde guarda uma lista com os pares que lá caíram.",
           "As colisões ficam resolvidas dentro do próprio balde."),
    _flash("Qual é o pior caso de uma pesquisa, com encadeamento?", "O(n), se todas as chaves caírem no mesmo balde.",
           "Nesse caso a tabela comporta-se como uma lista."),
    _flash("Porque se duplica a capacidade ao redimensionar?", "Para que a operação seja rara e o custo médio continue constante.",
           "Somar um valor fixo obrigaria a redistribuir com demasiada frequência."),
]
