"""Gera os cartões dos projetos e o gráfico de linguagens com dados da API do GitHub.

Roda todo dia pelo GitHub Actions (.github/workflows/atualizar-perfil.yml) e só
usa a biblioteca padrão do Python. Para testar no computador:

    python scripts/gerar_cartoes.py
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

# Repositório, título do cartão e contexto do projeto
DESTAQUES = [
    ("calculadora-penal", "Calculadora Penal", "Projeto de extensão · PAE de Kotlin · 2026"),
    ("calculador-de-trastes", "Calculador de Trastes", "Projeto de extensão · PAE de Clojure · 2026"),
    ("guia-turistico", "Guia Turístico", "Projeto em grupo · LP1 (ECM251) · 2026"),
]

FUNDO = "#0B0714"
BORDA = "#2B2242"
ROXO = "#6E32C8"
DOURADO = "#FDB927"
TITULO = "#F6F2FF"
LILAS = "#C4A2FF"
TEXTO = "#D9D1EE"
CINZA = "#A39BB8"
CORES_DO_GRAFICO = ["#FDB927", "#9B6BFF", "#E3D7FF", "#6E32C8", "#F7D774", "#8A7FA8"]
COR_DA_LINGUAGEM = {"Java": "#b07219", "Kotlin": "#A97BFF", "Clojure": "#db5855", "Python": "#3572A5",
                    "JavaScript": "#f1e05a", "C": "#555555", "HTML": "#e34c26", "CSS": "#663399"}
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"
LARGURA = 480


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


def moldura(largura, altura, conteudo):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">
<defs>
<clipPath id="moldura"><rect width="{largura}" height="{altura}" rx="14"/></clipPath>
<radialGradient id="brilho"><stop offset="0" stop-color="{ROXO}" stop-opacity="0.45"/><stop offset="1" stop-color="{ROXO}" stop-opacity="0"/></radialGradient>
</defs>
<g clip-path="url(#moldura)">
<rect width="{largura}" height="{altura}" fill="{FUNDO}"/>
<circle cx="{largura}" cy="0" r="260" fill="url(#brilho)"/>
</g>
<rect x="0.5" y="0.5" width="{largura - 1}" height="{altura - 1}" rx="14" fill="none" stroke="{BORDA}"/>
{conteudo}
</svg>
'''


def cartao(repo, titulo, contexto, linhas_maximas):
    linhas = textwrap.wrap(repo.get("description") or "", width=50)[:linhas_maximas]
    base = 104 + 21 * (linhas_maximas - 1) + 38
    altura = base + 24
    partes = [
        f'<line x1="26" y1="26" x2="26" y2="{altura - 26}" stroke="{DOURADO}" stroke-width="3" stroke-linecap="round"/>',
        f'<text x="46" y="50" font-family="{SANS}" font-size="21" font-weight="700" fill="{TITULO}">{escape(titulo)}</text>',
        f'<text x="46" y="74" font-family="{MONO}" font-size="12.5" fill="{LILAS}">{escape(contexto)}</text>',
    ]
    for i, linha in enumerate(linhas):
        partes.append(f'<text x="46" y="{104 + 21 * i}" font-family="{SANS}" font-size="14.5" fill="{TEXTO}">{escape(linha)}</text>')
    linguagem = repo.get("language") or ""
    x = 46
    if linguagem:
        partes.append(f'<circle cx="{x + 6}" cy="{base - 5}" r="6" fill="{COR_DA_LINGUAGEM.get(linguagem, CINZA)}"/>')
        partes.append(f'<text x="{x + 18}" y="{base}" font-family="{SANS}" font-size="14" fill="{CINZA}">{escape(linguagem)}</text>')
        x += 18 + len(linguagem) * 8 + 18
    for topico in repo.get("topics", []):
        largura = len(topico) * 6.9 + 16
        if x + largura > LARGURA - 20:
            break
        partes.append(f'<rect x="{x}" y="{base - 16}" width="{largura:.0f}" height="22" rx="11" fill="none" '
                      f'stroke="{DOURADO}" stroke-opacity="0.55"/>')
        partes.append(f'<text x="{x + 8}" y="{base - 1}" font-family="{MONO}" font-size="11.5" fill="{DOURADO}">{escape(topico)}</text>')
        x += largura + 8
    return moldura(LARGURA, altura, "\n".join(partes))


def grafico_de_linguagens(repos):
    total = {}
    for repo in repos:
        for nome, quantidade in api(f"/repos/{USUARIO}/{repo['name']}/languages").items():
            total[nome] = total.get(nome, 0) + quantidade
    ordem = sorted(total.items(), key=lambda item: -item[1])
    if len(ordem) > 6:
        ordem = ordem[:5] + [("Outras", sum(q for _, q in ordem[5:]))]
    soma = sum(q for _, q in ordem) or 1
    hoje = datetime.now(timezone(timedelta(hours=-3))).strftime("%d/%m/%Y")

    largura, altura, x0, largura_barra = 1000, 150, 40, 920
    partes = [
        f'<text x="{x0}" y="46" font-family="{SANS}" font-size="20" font-weight="700" fill="{TITULO}">Linguagens nos meus repositórios</text>',
        f'<text x="{x0 + largura_barra}" y="46" text-anchor="end" font-family="{MONO}" font-size="12" fill="{CINZA}">atualizado em {hoje}</text>',
        f'<clipPath id="barra"><rect x="{x0}" y="66" width="{largura_barra}" height="14" rx="7"/></clipPath>',
    ]
    segmentos, x = [], x0
    for i, (nome, quantidade) in enumerate(ordem):
        w = largura_barra * quantidade / soma
        segmentos.append(f'<rect x="{x:.1f}" y="66" width="{w + 0.5:.1f}" height="14" fill="{CORES_DO_GRAFICO[i]}"/>')
        x += w
    partes.append(f'<g clip-path="url(#barra)">{"".join(segmentos)}</g>')
    for i, (nome, quantidade) in enumerate(ordem):
        lx = x0 + i * (largura_barra / 6)
        porcentagem = f"{100 * quantidade / soma:.1f}".replace(".", ",") + "%"
        partes.append(f'<circle cx="{lx + 6:.1f}" cy="113" r="6" fill="{CORES_DO_GRAFICO[i]}"/>')
        partes.append(f'<text x="{lx + 18:.1f}" y="118" font-family="{SANS}" font-size="15" fill="{TITULO}">{escape(nome)} '
                      f'<tspan fill="{CINZA}">{porcentagem}</tspan></text>')
    return moldura(largura, altura, "\n".join(partes))


def main():
    repos = repositorios()
    por_nome = {r["name"]: r for r in repos}
    destaques = [(por_nome[nome], titulo, contexto) for nome, titulo, contexto in DESTAQUES if nome in por_nome]
    linhas_maximas = max((len(textwrap.wrap(r.get("description") or "", width=50)[:3]) for r, _, _ in destaques), default=1)
    PASTA.mkdir(parents=True, exist_ok=True)
    for repo, titulo, contexto in destaques:
        (PASTA / f"projeto-{repo['name']}.svg").write_text(cartao(repo, titulo, contexto, max(linhas_maximas, 1)), encoding="utf-8")
        print("cartão:", repo["name"])
    (PASTA / "linguagens.svg").write_text(grafico_de_linguagens(repos), encoding="utf-8")
    print("linguagens: ok")


if __name__ == "__main__":
    main()
