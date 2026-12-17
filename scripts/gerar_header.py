"""Gera assets/header.svg: o código do banner do LinkedIn sendo digitado.

O texto vira contorno vetorial (com a fontTools), então quem abre o perfil vê a
mesma letra em qualquer computador, sem precisar ter a fonte instalada.

Uso:  pip install fonttools
      python scripts/gerar_header.py SourceCodePro-Regular.ttf SourceCodePro-Bold.ttf
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

SAIDA = Path(__file__).resolve().parent.parent / "assets" / "header.svg"
LARGURA, ALTURA = 1200, 340

# Cores do banner
FUNDO = "#0B0714"
ROXO = "#6E32C8"
ROXO_CLARO = "#7A3CD9"
DOURADO = "#FDB927"
PALAVRA_CHAVE = "#C4A2FF"
IDENTIFICADOR = "#F6F2FF"
CHAVE = "#E3D7FF"
PONTUACAO = "#A39BB8"
APAGADO = "#B9A6E0"

CODIGO = [
    [("const", PALAVRA_CHAVE), (" ", PONTUACAO), ("vinicius", IDENTIFICADOR), (" = {", PONTUACAO)],
    [("  role", CHAVE), (": ", PONTUACAO), ('"Computer Engineering Student @ IMT"', DOURADO), (",", PONTUACAO)],
    [("  seeking", CHAVE), (": ", PONTUACAO), ('"Software Development Internship"', DOURADO), (",", PONTUACAO)],
    [("  stack", CHAVE), (": [", PONTUACAO), ('"Java"', DOURADO), (", ", PONTUACAO), ('"SQL"', DOURADO),
     (", ", PONTUACAO), ('"Kotlin"', DOURADO), (", ", PONTUACAO), ('"Clojure"', DOURADO), ("],", PONTUACAO)],
    [("  goal", CHAVE), (": ", PONTUACAO), ('"where technology meets sports"', DOURADO), (",", PONTUACAO)],
    [("};", PONTUACAO)],
]
SEGUNDOS_POR_LETRA = 0.032
PAUSA_ENTRE_LINHAS = 0.15
INICIO = 0.6


class Fonte:
    """Transforma texto em <use> de glifos guardados uma vez só em <defs>."""

    def __init__(self, caminho, prefixo):
        self.ttf = TTFont(caminho)
        self.glifos = self.ttf.getGlyphSet()
        self.cmap = self.ttf.getBestCmap()
        self.upm = self.ttf["head"].unitsPerEm
        self.prefixo = prefixo
        self.ids = {}

    def avanco(self, letra, tamanho):
        return self.ttf["hmtx"][self.cmap[ord(letra)]][0] * tamanho / self.upm

    def desenhar(self, texto, x, y, tamanho):
        escala = tamanho / self.upm
        partes = []
        for letra in texto:
            nome = self.cmap[ord(letra)]
            if letra != " ":
                if nome not in self.ids:
                    self.ids[nome] = f"{self.prefixo}{len(self.ids)}"
                partes.append(f'<use href="#{self.ids[nome]}" transform="translate({x:.2f} {y:.2f}) '
                              f'scale({escala:.5f} {-escala:.5f})"/>')
            x += self.avanco(letra, tamanho)
        return "".join(partes), x

    def definicoes(self):
        caminhos = []
        for nome, gid in self.ids.items():
            caneta = SVGPathPen(self.glifos)
            self.glifos[nome].draw(caneta)
            caminhos.append(f'<path id="{gid}" d="{caneta.getCommands()}"/>')
        return "\n".join(caminhos)


def estrela(cx, cy, raio, miolo):
    pontos = []
    for i in range(8):
        r = raio if i % 2 == 0 else miolo
        dx, dy = [(0, -1), (0.7071, -0.7071), (1, 0), (0.7071, 0.7071),
                  (0, 1), (-0.7071, 0.7071), (-1, 0), (-0.7071, -0.7071)][i]
        pontos.append(f"{cx + dx * r:.1f},{cy + dy * r:.1f}")
    return " ".join(pontos)


def gerar(regular, negrito):
    r = Fonte(regular, "r")
    b = Fonte(negrito, "b")
    corpo = []

    # Nome e curso, à esquerda
    g, _ = b.desenhar("Vinícius Valeriano", 64, 152, 40)
    corpo.append(f'<g fill="{IDENTIFICADOR}">{g}</g>')
    g, _ = r.desenhar("Engenharia de Computação · IMT", 66, 192, 20)
    corpo.append(f'<g fill="{PALAVRA_CHAVE}">{g}</g>')
    corpo.append(f'<line x1="66" y1="222" x2="126" y2="222" stroke="{DOURADO}" stroke-width="3" stroke-linecap="round"/>')

    # Linhas de código apagadas ao fundo, como no banner
    apagadas = [("16", "// Code. Build. Repeat.", 34), ("29", 'System.out.println("Hello, Mauá!");', 318)]
    for numero, texto, y in apagadas:
        g1, _ = r.desenhar(numero, 520, y, 16)
        g2, _ = r.desenhar(texto, 600, y, 16)
        corpo.append(f'<g fill="{APAGADO}" opacity="0.2">{g1}{g2}</g>')

    # Bloco de código digitado linha por linha
    x0, tamanho, altura_linha, y0 = 600, 20, 33, 96
    largura_letra = r.avanco("a", tamanho)
    recortes, tempo = [], INICIO
    for i, linha in enumerate(CODIGO):
        y = y0 + i * altura_linha
        x = x0
        tokens = []
        for texto, cor in linha:
            g, x = r.desenhar(texto, x, y, tamanho)
            if g:
                tokens.append(f'<g fill="{cor}">{g}</g>')
        letras = sum(len(t) for t, _ in linha)
        larguras = ";".join(f"{k * largura_letra + 2:.1f}" for k in range(letras + 1))
        duracao = letras * SEGUNDOS_POR_LETRA
        recortes.append(
            f'<clipPath id="linha{i}"><rect x="{x0 - 2}" y="{y - tamanho}" height="{tamanho * 1.4:.1f}" width="0">'
            f'<animate attributeName="width" values="{larguras}" calcMode="discrete" dur="{duracao:.2f}s" '
            f'begin="{tempo:.2f}s" fill="freeze"/></rect></clipPath>')
        corpo.append(f'<g clip-path="url(#linha{i})">{"".join(tokens)}</g>')
        tempo += duracao + PAUSA_ENTRE_LINHAS
        fim_da_ultima_linha, y_ultima = x, y

    # Cursor piscando depois do "};"
    corpo.append(
        f'<rect x="{fim_da_ultima_linha + 4:.1f}" y="{y_ultima - tamanho * 0.8:.1f}" width="{largura_letra * 0.55:.1f}" '
        f'height="{tamanho:.1f}" fill="{DOURADO}" opacity="0"><animate attributeName="opacity" values="1;0" '
        f'calcMode="discrete" dur="1.1s" begin="{tempo:.2f}s" repeatCount="indefinite"/></rect>')

    codigo_em_texto = " ".join("".join(t for t, _ in linha).strip() for linha in CODIGO)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{LARGURA}" height="{ALTURA}" viewBox="0 0 {LARGURA} {ALTURA}" role="img" aria-label="Vinícius Valeriano, Engenharia de Computação no IMT">
<title>{codigo_em_texto.replace("&", "&amp;").replace("<", "&lt;")}</title>
<defs>
<clipPath id="moldura"><rect width="{LARGURA}" height="{ALTURA}" rx="18"/></clipPath>
<radialGradient id="brilho1"><stop offset="0" stop-color="{ROXO}" stop-opacity="0.8"/><stop offset="1" stop-color="{ROXO}" stop-opacity="0"/></radialGradient>
<radialGradient id="brilho2"><stop offset="0" stop-color="{ROXO_CLARO}" stop-opacity="0.65"/><stop offset="1" stop-color="{ROXO_CLARO}" stop-opacity="0"/></radialGradient>
<radialGradient id="brilho3"><stop offset="0" stop-color="{DOURADO}" stop-opacity="0.16"/><stop offset="1" stop-color="{DOURADO}" stop-opacity="0"/></radialGradient>
{r.definicoes()}
{b.definicoes()}
{"".join(recortes)}
</defs>
<g clip-path="url(#moldura)">
<rect width="{LARGURA}" height="{ALTURA}" fill="{FUNDO}"/>
<circle cx="0" cy="0" r="400" fill="url(#brilho1)"/>
<circle cx="{LARGURA}" cy="{ALTURA}" r="360" fill="url(#brilho2)"/>
<circle cx="1030" cy="370" r="230" fill="url(#brilho3)"/>
<circle cx="-40" cy="-260" r="400" fill="none" stroke="{DOURADO}" stroke-opacity="0.45" stroke-width="1.6"/>
<circle cx="1290" cy="640" r="420" fill="none" stroke="{DOURADO}" stroke-opacity="0.4" stroke-width="1.6"/>
<line x1="566" y1="72" x2="566" y2="272" stroke="{DOURADO}" stroke-width="3" stroke-linecap="round"/>
<polygon points="{estrela(1150, 46, 13, 2.6)}" fill="{DOURADO}"/>
{chr(10).join(corpo)}
</g>
</svg>
'''
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(svg, encoding="utf-8")
    print(f"{SAIDA.name}: {len(svg.encode()) // 1024} KB, digitação termina em {tempo:.1f}s")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Uso: python scripts/gerar_header.py FONTE_REGULAR.ttf FONTE_BOLD.ttf")
    gerar(sys.argv[1], sys.argv[2])
