"""Gera os cartões do perfil: seções, sobre, trajetória, projetos, stack e linguagens.

Roda todo dia pelo GitHub Actions (.github/workflows/atualizar-perfil.yml) e só usa a
biblioteca padrão do Python. Os textos ficam nas listas logo abaixo; a descrição dos
projetos e as linguagens vêm da API do GitHub, e o semestre se atualiza sozinho.

Para testar no computador:  python scripts/gerar_cartoes.py
"""
import json
import os
import textwrap
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

USUARIO = os.environ.get("USUARIO", "vinivalerianocf-dev")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
PASTA = Path(__file__).resolve().parent.parent / "assets"
HOJE = datetime.now(timezone(timedelta(hours=-3)))


def semestre(data):
    """6º semestre no 2º semestre de 2026; sobe um em fevereiro e outro em agosto (janeiro é férias)."""
    if data.month >= 2:
        periodo = data.year * 2 + (1 if data.month >= 8 else 0)
    else:
        periodo = (data.year - 1) * 2 + 1
    return max(6, min(10, 6 + periodo - (2026 * 2 + 1)))


# ----------------------------------------------------------------- textos do perfil
SOBRE = [
    ("AGORA", "Estudando e buscando estágio em desenvolvimento de software"),
    ("CURSO", f"Engenharia de Computação · Instituto Mauá de Tecnologia · {semestre(HOJE)}º semestre"),
    ("FORMATURA", "Prevista para dezembro de 2028"),
    ("INTERESSE", "Desenvolvimento full-stack e tecnologia aplicada ao esporte"),
    ("IDIOMAS", "Português nativo · Inglês avançado"),
]

TRAJETORIA = [
    ("2022 – 2024", "EBIMEX", "Auxiliar administrativo e financeiro",
     "Planilhas de cotação, fechamento financeiro e apuração de ICMS de importações."),
    ("2025", "Exército Brasileiro", "Atirador · Tiro de Guerra",
     "Serviço militar das 6h às 8h, de segunda a sábado, em paralelo ao 2º ano da faculdade."),
    ("2026", "Projetos de extensão", "IMT · PAEs de Kotlin e de Clojure",
     "Dois sistemas feitos para parceiros reais: um escritório de advocacia e um luthier."),
]

DESTAQUES = [
    {"repo": "calculadora-penal", "titulo": "Calculadora Penal", "categoria": "MOBILE · API REST · DIREITO",
     "contexto": "Projeto de extensão · PAE de Kotlin · 2026", "selo": "parceria real",
     "destaque": "29 testes automatizados", "stack": ["Kotlin", "Android", "Ktor", "MySQL", "Retrofit"],
     "largo": True},  # cartão em largura total, como projeto principal
    {"repo": "calculador-de-trastes", "titulo": "Calculador de Trastes", "categoria": "API REST · FUNCIONAL · MÚSICA",
     "contexto": "Projeto de extensão · PAE de Clojure · 2026", "selo": "parceria real",
     "destaque": "12 testes automatizados", "stack": ["Clojure", "Ring", "Compojure", "JavaScript"]},
    {"repo": "guia-turistico", "titulo": "Guia Turístico", "categoria": "DESKTOP · CLIENTE-SERVIDOR · TURISMO",
     "contexto": "Projeto em grupo · LP1 (ECM251) · 2026", "selo": "em grupo",
     "destaque": "5 idiomas · uma thread por cliente", "stack": ["Java", "Swing", "Sockets", "MySQL"]},
]

STACK = [
    ("LINGUAGENS", ["Java", "Kotlin", "Clojure", "SQL", "C", "Python"]),
    ("BACK-END E DADOS", ["APIs REST", "Ktor", "Ring", "Compojure", "JDBC", "MySQL"]),
    ("MOBILE E DESKTOP", ["Android", "Retrofit", "Swing"]),
    ("FERRAMENTAS", ["Git", "GitHub", "IntelliJ IDEA", "Android Studio", "VS Code", "MySQL Workbench", "Postman"]),
]

SECOES = {
    "sobre": "// quem sou",
    "trajetoria": "// 2022 → hoje",
    "projetos": "// {n} repositórios",
    "stack": "// o que já usei em projeto",
    "linguagens": "// dados da API do GitHub",
    "contato": "// aberto a estágio",
}

# ----------------------------------------------------------------- visual (cores do banner)
FUNDO = "#0B0714"
BORDA = "#2B2242"
ROXO = "#6E32C8"
DOURADO = "#FDB927"
TITULO = "#F6F2FF"
CLARO = "#E6E0F5"
LILAS = "#C4A2FF"
LAVANDA = "#E3D7FF"
VIOLETA = "#9B6BFF"
OURO_CLARO = "#F7D774"
TEXTO = "#D9D1EE"
CINZA = "#A39BB8"
COMENTARIO = "#7E7499"
CORES = [DOURADO, LILAS, LAVANDA, VIOLETA, OURO_CLARO, "#8A7FA8"]
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"


def api(caminho):
    cabecalhos = {"Accept": "application/vnd.github+json", "User-Agent": USUARIO}
    if TOKEN:
        cabecalhos["Authorization"] = f"Bearer {TOKEN}"
    pedido = urllib.request.Request("https://api.github.com" + caminho, headers=cabecalhos)
    with urllib.request.urlopen(pedido, timeout=30) as resposta:
        return json.load(resposta)


def repositorios():
    nomes = os.environ.get("REPOS")  # só para testes: lista de repositórios separados por vírgula
    if nomes:
        lista = [api(f"/repos/{USUARIO}/{nome}") for nome in nomes.split(",")]
    else:
        lista = api(f"/users/{USUARIO}/repos?per_page=100&type=owner")
    return [r for r in lista if not r["fork"] and not r.get("archived") and r["name"] != USUARIO]


# ----------------------------------------------------------------- peças de desenho
def texto(x, y, conteudo, tamanho, cor, fonte=SANS, peso=None, ancora=None, espaco=None):
    extra = ""
    if peso:
        extra += f' font-weight="{peso}"'
    if ancora:
        extra += f' text-anchor="{ancora}"'
    if espaco:
        extra += f' letter-spacing="{espaco}"'
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fonte}" font-size="{tamanho}" '
            f'fill="{cor}"{extra}>{escape(conteudo)}</text>')


def pilula(x, y, rotulo, cor, tamanho=12, espaco=0.0):
    largura = len(rotulo) * (tamanho * 0.6 + espaco) + 18
    desenho = (f'<rect x="{x:.1f}" y="{y - 16:.1f}" width="{largura:.1f}" height="24" rx="12" fill="{cor}" '
               f'fill-opacity="0.08" stroke="{cor}" stroke-opacity="0.5"/>'
               + texto(x + 9, y, rotulo, tamanho, cor, MONO, espaco=espaco or None))
    return desenho, largura


def losango(x, y, cor, lado=8):
    centro_x, centro_y = x + lado / 2, y + lado / 2
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{lado}" height="{lado}" fill="{cor}" '
            f'transform="rotate(45 {centro_x:.1f} {centro_y:.1f})"/>')


def svg(largura, altura, conteudo, moldura=True):
    fundo = ""
    if moldura:
        fundo = f'''<defs>
<clipPath id="moldura"><rect width="{largura}" height="{altura}" rx="14"/></clipPath>
<radialGradient id="brilho"><stop offset="0" stop-color="{ROXO}" stop-opacity="0.4"/><stop offset="1" stop-color="{ROXO}" stop-opacity="0"/></radialGradient>
</defs>
<g clip-path="url(#moldura)"><rect width="{largura}" height="{altura}" fill="{FUNDO}"/><circle cx="{largura}" cy="0" r="260" fill="url(#brilho)"/></g>
<rect x="0.5" y="0.5" width="{largura - 1}" height="{altura - 1}" rx="14" fill="none" stroke="{BORDA}"/>'''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
            f'viewBox="0 0 {largura} {altura}">\n{fundo}\n{conteudo}\n</svg>\n')


# ----------------------------------------------------------------- cartões
def secao(nome, comentario):
    codigo = (f'<text x="36" y="35" font-family="{MONO}" font-size="17">'
              f'<tspan fill="{TITULO}">vinicius</tspan><tspan fill="{CINZA}">.</tspan>'
              f'<tspan fill="{LILAS}">{escape(nome)}</tspan><tspan fill="{CINZA}">()</tspan></text>')
    partes = [f'<rect x="18" y="16" width="3" height="24" rx="1.5" fill="{DOURADO}"/>', codigo,
              texto(976, 34, comentario, 13, COMENTARIO, MONO, ancora="end")]
    return svg(1000, 56, "\n".join(partes))


def sobre():
    partes = []
    for i, (chave, valor) in enumerate(SOBRE):
        y = 50 + 36 * i
        partes.append(losango(42, y - 11, CORES[i]))
        partes.append(texto(64, y, chave, 12.5, CORES[i], MONO, peso="700", espaco=1.5))
        partes.append(texto(214, y, valor, 16, CLARO))
    return svg(1000, 50 + 36 * (len(SOBRE) - 1) + 36, "\n".join(partes))


def trajetoria():
    largura, altura, vao = 1000, 196, 20
    largura_cartao = (largura - 2 * vao) / 3
    partes = []
    for i, (anos, titulo, papel, descricao) in enumerate(TRAJETORIA):
        x = i * (largura_cartao + vao)
        partes.append(f'<rect x="{x + 0.5:.1f}" y="0.5" width="{largura_cartao - 1:.1f}" height="{altura - 1}" '
                      f'rx="12" fill="{FUNDO}" stroke="{BORDA}"/>')
        partes.append(f'<rect x="{x + 22:.1f}" y="0" width="64" height="3" rx="1.5" fill="{CORES[i]}"/>')
        partes.append(texto(x + 22, 40, anos, 12.5, CORES[i], MONO, peso="700", espaco=1.2))
        partes.append(texto(x + 22, 68, titulo, 18, TITULO, peso="700"))
        partes.append(texto(x + 22, 92, papel, 13.5, LILAS))
        for j, linha in enumerate(textwrap.wrap(descricao, 38)[:3]):
            partes.append(texto(x + 22, 122 + 20 * j, linha, 13.5, TEXTO))
    return svg(largura, altura, "\n".join(partes), moldura=False)


def colunas(d):
    return 100 if d.get("largo") else 50


def cartao(repo, d, linhas_maximas):
    largura = 1000 if d.get("largo") else 480
    linhas = textwrap.wrap(repo.get("description") or "", colunas(d))[:linhas_maximas]
    y_descricao = 128
    y_destaque = y_descricao + 21 * (linhas_maximas - 1) + 32
    y_pilulas = y_destaque + 38
    altura = y_pilulas + 26
    cor_do_selo = DOURADO if d["selo"] == "parceria real" else LAVANDA
    selo, largura_selo = pilula(0, 0, d["selo"].upper(), cor_do_selo, 10.5, 1.0)
    partes = [
        f'<line x1="26" y1="24" x2="26" y2="{altura - 24}" stroke="{DOURADO}" stroke-width="3" stroke-linecap="round"/>',
        texto(46, 40, d["categoria"], 11.5, LILAS, MONO, peso="700", espaco=1.2),
        f'<g transform="translate({largura - 22 - largura_selo:.1f} 39)">{selo}</g>',
        texto(46, 74, d["titulo"], 21, TITULO, peso="700"),
        texto(46, 98, d["contexto"], 12, CINZA, MONO),
    ]
    for i, linha in enumerate(linhas):
        partes.append(texto(46, y_descricao + 21 * i, linha, 14.5, TEXTO))
    partes.append(losango(47, y_destaque - 10, DOURADO, 7))
    partes.append(texto(64, y_destaque, d["destaque"], 13.5, DOURADO, peso="600"))
    x = 46
    for item in d["stack"]:
        desenho, w = pilula(x, y_pilulas, item, LAVANDA)
        if x + w > largura - 20:
            break
        partes.append(desenho)
        x += w + 8
    return svg(largura, altura, "\n".join(partes))


def stack():
    partes, y = [], 46
    for i, (rotulo, itens) in enumerate(STACK):
        partes.append(texto(40, y, rotulo, 12, CORES[i], MONO, peso="700", espaco=1.2))
        x = 230
        for item in itens:
            desenho, w = pilula(x, y, item, CORES[i])
            if x + w > 970:
                x, y = 230, y + 34
                desenho, w = pilula(x, y, item, CORES[i])
            partes.append(desenho)
            x += w + 8
        y += 44
    return svg(1000, y - 44 + 34, "\n".join(partes))


def linguagens(repos):
    total = {}
    for repo in repos:
        for nome, quantidade in api(f"/repos/{USUARIO}/{repo['name']}/languages").items():
            total[nome] = total.get(nome, 0) + quantidade
    ordem = sorted(total.items(), key=lambda item: -item[1])
    if len(ordem) > 6:
        ordem = ordem[:5] + [("Outras", sum(q for _, q in ordem[5:]))]
    soma = sum(q for _, q in ordem) or 1
    x0, largura_barra = 40, 920
    partes = [
        texto(x0, 42, "POR VOLUME DE CÓDIGO NOS PROJETOS EM DESTAQUE", 12, DOURADO, MONO, peso="700", espaco=1.2),
        texto(x0 + largura_barra, 42, f"atualizado em {HOJE:%d/%m/%Y}", 12, CINZA, MONO, ancora="end"),
        f'<clipPath id="barra"><rect x="{x0}" y="60" width="{largura_barra}" height="14" rx="7"/></clipPath>',
    ]
    segmentos, x = [], x0
    for i, (nome, quantidade) in enumerate(ordem):
        w = largura_barra * quantidade / soma
        segmentos.append(f'<rect x="{x:.1f}" y="60" width="{w + 0.5:.1f}" height="14" fill="{CORES[i]}"/>')
        x += w
    partes.append(f'<g clip-path="url(#barra)">{"".join(segmentos)}</g>')
    for i, (nome, quantidade) in enumerate(ordem):
        lx = x0 + i * (largura_barra / 6)
        porcentagem = f"{100 * quantidade / soma:.1f}".replace(".", ",") + "%"
        partes.append(f'<circle cx="{lx + 6:.1f}" cy="107" r="6" fill="{CORES[i]}"/>')
        partes.append(f'<text x="{lx + 18:.1f}" y="112" font-family="{SANS}" font-size="15" fill="{TITULO}">'
                      f'{escape(nome)} <tspan fill="{CINZA}">{porcentagem}</tspan></text>')
    return svg(1000, 140, "\n".join(partes))


def botao_linkedin():
    partes = [f'<rect x="1" y="1" width="258" height="46" rx="23" fill="{DOURADO}" fill-opacity="0.08" '
              f'stroke="{DOURADO}" stroke-opacity="0.7"/>',
              texto(130, 30, "LINKEDIN  ↗  in/vinivalerianocf", 13, DOURADO, MONO, peso="700", ancora="middle")]
    return svg(260, 48, "\n".join(partes), moldura=False)


def main():
    repos = repositorios()
    por_nome = {r["name"]: r for r in repos}
    destaques = [(por_nome[d["repo"]], d) for d in DESTAQUES if d["repo"] in por_nome]
    PASTA.mkdir(parents=True, exist_ok=True)

    def salvar(nome, conteudo):
        (PASTA / nome).write_text(conteudo, encoding="utf-8")
        print("gerado:", nome)

    for nome, comentario in SECOES.items():
        salvar(f"secao-{nome}.svg", secao(nome, comentario.format(n=len(destaques))))
    salvar("sobre.svg", sobre())
    salvar("trajetoria.svg", trajetoria())
    def linhas(r, d):
        return len(textwrap.wrap(r.get("description") or "", colunas(d))[:3])

    # os cartões pequenos ficam lado a lado, então usam a mesma altura
    linhas_pequenos = max((linhas(r, d) for r, d in destaques if not d.get("largo")), default=1)
    for repo, d in destaques:
        maximo = linhas(repo, d) if d.get("largo") else linhas_pequenos
        salvar(f"projeto-{repo['name']}.svg", cartao(repo, d, max(maximo, 1)))
    salvar("stack.svg", stack())
    # só os projetos em destaque entram no gráfico (repositórios de teste ficam de fora)
    salvar("linguagens.svg", linguagens([r for r, _ in destaques]))
    salvar("botao-linkedin.svg", botao_linkedin())


if __name__ == "__main__":
    main()
