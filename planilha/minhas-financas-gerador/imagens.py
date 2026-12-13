"""Banners e ilustrações da planilha Minhas Finanças (gerados com PIL, em 2x para ficar nítido)."""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

F = '/usr/share/fonts/opentype/inter/'
def fonte(peso, tam):
    return ImageFont.truetype(F + {'black': 'InterDisplay-Black.otf', 'bold': 'Inter-ExtraBold.otf', 'semi': 'Inter-SemiBold.otf', 'med': 'Inter-Medium.otf'}[peso], tam)

LIMA = (198, 242, 78)
ESCURO = (11, 18, 32)

def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def gradiente(w, h, c1, c2, c3=None):
    img = Image.new('RGB', (w, h))
    px = img.load()
    for x in range(w):
        t = x / (w - 1)
        if c3:
            a, b, tt = (c1, c2, t * 2) if t < .5 else (c2, c3, (t - .5) * 2)
        else:
            a, b, tt = c1, c2, t
        cor = tuple(int(a[i] + (b[i] - a[i]) * tt) for i in range(3))
        for y in range(h):
            px[x, y] = cor
    return img

def brilho(img, cx, cy, r, cor, alfa=90):
    camada = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=cor + (alfa,))
    camada = camada.filter(ImageFilter.GaussianBlur(r * .45))
    img.alpha_composite(camada)

# ------------------------------------------------------------------ ícones desenhados (em caixa s x s)
def icone(d, nome, x, y, s, cor, fundo):
    w = int(max(3, s // 14))
    def L(*p): d.line(p, fill=cor, width=w, joint='curve')
    if nome == 'painel':
        for i, hh in enumerate([.35, .6, .45, .85]):
            bx = x + s * (.14 + i * .2)
            d.rounded_rectangle((bx, y + s * (.9 - hh * .75), bx + s * .13, y + s * .9), radius=s * .04, fill=cor)
    elif nome == 'lista':
        for i in range(3):
            yy = y + s * (.27 + i * .23)
            d.ellipse((x + s * .14, yy - s * .05, x + s * .24, yy + s * .05), fill=cor)
            L(x + s * .34, yy, x + s * .86, yy)
    elif nome == 'banco':
        d.polygon([(x + s * .5, y + s * .12), (x + s * .1, y + s * .36), (x + s * .9, y + s * .36)], fill=cor)
        for i in range(4):
            bx = x + s * (.18 + i * .19)
            d.rectangle((bx, y + s * .42, bx + s * .09, y + s * .74), fill=cor)
        d.rectangle((x + s * .1, y + s * .78, x + s * .9, y + s * .86), fill=cor)
    elif nome == 'cartao':
        d.rounded_rectangle((x + s * .1, y + s * .24, x + s * .9, y + s * .78), radius=s * .08, fill=cor)
        d.rectangle((x + s * .1, y + s * .36, x + s * .9, y + s * .46), fill=fundo)
        d.rounded_rectangle((x + s * .18, y + s * .58, x + s * .4, y + s * .68), radius=s * .02, fill=fundo)
    elif nome == 'repetir':
        d.arc((x + s * .16, y + s * .16, x + s * .84, y + s * .84), 200, 340, fill=cor, width=w)
        d.arc((x + s * .16, y + s * .16, x + s * .84, y + s * .84), 20, 160, fill=cor, width=w)
        d.polygon([(x + s * .8, y + s * .2), (x + s * .86, y + s * .42), (x + s * .64, y + s * .36)], fill=cor)
        d.polygon([(x + s * .2, y + s * .8), (x + s * .14, y + s * .58), (x + s * .36, y + s * .64)], fill=cor)
    elif nome == 'maleta':
        d.rounded_rectangle((x + s * .12, y + s * .3, x + s * .88, y + s * .82), radius=s * .07, fill=cor)
        d.rounded_rectangle((x + s * .36, y + s * .16, x + s * .64, y + s * .32), radius=s * .04, outline=cor, width=w)
        d.rectangle((x + s * .12, y + s * .5, x + s * .88, y + s * .55), fill=fundo)
    elif nome == 'alvo':
        for i, r in enumerate([.38, .26, .13]):
            d.ellipse((x + s * (.5 - r), y + s * (.5 - r), x + s * (.5 + r), y + s * (.5 + r)), fill=cor if i % 2 == 0 else fundo)
    elif nome == 'cofrinho':
        d.ellipse((x + s * .14, y + s * .28, x + s * .82, y + s * .8), fill=cor)
        d.polygon([(x + s * .3, y + s * .34), (x + s * .34, y + s * .16), (x + s * .46, y + s * .3)], fill=cor)
        d.rectangle((x + s * .26, y + s * .74, x + s * .36, y + s * .88), fill=cor)
        d.rectangle((x + s * .6, y + s * .74, x + s * .7, y + s * .88), fill=cor)
        d.rectangle((x + s * .4, y + s * .36, x + s * .56, y + s * .41), fill=fundo)
        d.ellipse((x + s * .6, y + s * .45, x + s * .66, y + s * .51), fill=fundo)
    elif nome == 'corrente':
        d.rounded_rectangle((x + s * .1, y + s * .36, x + s * .56, y + s * .64), radius=s * .14, outline=cor, width=int(w + 1))
        d.rounded_rectangle((x + s * .44, y + s * .36, x + s * .9, y + s * .64), radius=s * .14, outline=cor, width=int(w + 1))
    elif nome == 'calendario':
        d.rounded_rectangle((x + s * .14, y + s * .2, x + s * .86, y + s * .84), radius=s * .07, fill=cor)
        d.rectangle((x + s * .14, y + s * .34, x + s * .86, y + s * .4), fill=fundo)
        for i in range(3):
            for j in range(2):
                bx, by = x + s * (.24 + i * .2), y + s * (.48 + j * .17)
                d.rectangle((bx, by, bx + s * .1, by + s * .1), fill=fundo)
    elif nome == 'tag':
        d.polygon([(x + s * .14, y + s * .14), (x + s * .52, y + s * .14), (x + s * .88, y + s * .5), (x + s * .5, y + s * .88), (x + s * .14, y + s * .52)], fill=cor)
        d.ellipse((x + s * .28, y + s * .28, x + s * .38, y + s * .38), fill=fundo)
    elif nome == 'livro':
        d.polygon([(x + s * .5, y + s * .26), (x + s * .1, y + s * .2), (x + s * .1, y + s * .78), (x + s * .5, y + s * .84)], fill=cor)
        d.polygon([(x + s * .54, y + s * .26), (x + s * .9, y + s * .2), (x + s * .9, y + s * .78), (x + s * .54, y + s * .84)], fill=cor)
    elif nome in ('sobe', 'desce'):
        cima = nome == 'sobe'
        y0, y1 = (y + s * .82, y + s * .2) if cima else (y + s * .18, y + s * .8)
        L(x + s * .5, y0, x + s * .5, y1 + (s * .12 if cima else -s * .12))
        d.polygon([(x + s * .5, y1), (x + s * .24, y1 + (s * .3 if cima else -s * .3)), (x + s * .76, y1 + (s * .3 if cima else -s * .3))], fill=cor)
    elif nome == 'balanca':
        L(x + s * .5, y + s * .16, x + s * .5, y + s * .84)
        L(x + s * .16, y + s * .3, x + s * .84, y + s * .3)
        L(x + s * .3, y + s * .84, x + s * .7, y + s * .84)
        for cx in (.24, .76):
            d.pieslice((x + s * (cx - .16), y + s * .36, x + s * (cx + .16), y + s * .68), 0, 180, fill=cor)
    elif nome == 'estrela':
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = s * (.42 if i % 2 == 0 else .18)
            pts.append((x + s * .5 + r * math.cos(a), y + s * .52 + r * math.sin(a)))
        d.polygon(pts, fill=cor)
    elif nome == 'relogio':
        d.ellipse((x + s * .12, y + s * .12, x + s * .88, y + s * .88), outline=cor, width=int(w + 1))
        L(x + s * .5, y + s * .5, x + s * .5, y + s * .28)
        L(x + s * .5, y + s * .5, x + s * .68, y + s * .6)
    elif nome == 'grafico':
        pts = [(x + s * .12, y + s * .72), (x + s * .36, y + s * .48), (x + s * .56, y + s * .6), (x + s * .86, y + s * .24)]
        d.line(pts, fill=cor, width=int(w + 2), joint='curve')
        for p in pts:
            d.ellipse((p[0] - s * .05, p[1] - s * .05, p[0] + s * .05, p[1] + s * .05), fill=cor)


def banner(caminho, titulo, sub, nome_icone, cor_hex, largura_px, altura_px=88):
    """Faixa de topo de cada aba: gradiente escuro, brilho na cor da aba, ícone e título."""
    K = 2
    W, H = largura_px * K, altura_px * K
    cor = hexrgb(cor_hex)
    img = gradiente(W, H, (11, 18, 32), (22, 30, 52), (30, 27, 75)).convert('RGBA')
    brilho(img, int(W * .86), int(H * .2), int(H * 1.1), cor, 110)
    brilho(img, int(W * .62), int(H * 1.1), int(H * .8), LIMA, 55)
    d = ImageDraw.Draw(img)
    # bolinhas decorativas
    for i in range(14):
        cx = W * .7 + (i % 7) * H * .22
        cy = H * .25 + (i // 7) * H * .22
        d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(255, 255, 255, 40))
    # moedas / barras decorativas à direita
    for i, hh in enumerate([.3, .5, .42, .7, .58, .86]):
        bx = W * .9 + i * H * .1 - H * .3
        d.rounded_rectangle((bx, H * (.92 - hh * .7), bx + H * .06, H * .92), radius=6, fill=cor + (70 + i * 18,))
    s = int(H * .62)
    ix, iy = int(H * .2), int((H - s) / 2)
    d.rounded_rectangle((ix, iy, ix + s, iy + s), radius=int(s * .26), fill=cor + (255,))
    icone(d, nome_icone, ix + s * .14, iy + s * .14, s * .72, ESCURO, cor)
    tx = ix + s + int(H * .22)
    d.text((tx, H * .2), titulo, font=fonte('black', int(H * .34)), fill=(255, 255, 255))
    d.text((tx, H * .6), sub, font=fonte('med', int(H * .17)), fill=(190, 200, 220))
    img.convert('RGB').save(caminho, optimize=True)


def hero(caminho, largura_px, altura_px=150):
    """Topo do Painel: marca, frase e uma ilustração de app com gráfico."""
    K = 2
    W, H = largura_px * K, altura_px * K
    img = gradiente(W, H, (11, 18, 32), (25, 28, 60), (49, 46, 129)).convert('RGBA')
    brilho(img, int(W * .78), int(H * .1), int(H * .9), LIMA, 80)
    brilho(img, int(W * .95), int(H * .95), int(H * .8), (124, 92, 255), 120)
    brilho(img, int(W * .05), int(H * 1.0), int(H * .6), (54, 179, 126), 70)
    d = ImageDraw.Draw(img)
    # logo
    s = int(H * .42)
    lx, ly = int(H * .2), int(H * .18)
    d.rounded_rectangle((lx, ly, lx + s, ly + s), radius=int(s * .28), fill=LIMA + (255,))
    d.text((lx + s / 2, ly + s / 2), '$', font=fonte('black', int(s * .7)), fill=ESCURO, anchor='mm')
    d.text((lx + s + H * .1, ly - H * .02), 'Minhas Finanças', font=fonte('black', int(H * .26)), fill=(255, 255, 255))
    d.text((lx + s + H * .1, ly + H * .27), 'Planilha de controle financeiro pessoal', font=fonte('semi', int(H * .11)), fill=LIMA)
    d.text((lx, H * .74), 'Saiba quanto sobra, quanto dá para gastar por dia e onde economizar.',
           font=fonte('med', int(H * .085)), fill=(200, 208, 228))
    # "cartões" flutuantes à direita
    def card(x, y, w, h, titulo, valor, cor):
        sombra = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle((x + 6, y + 10, x + w + 6, y + h + 10), radius=26, fill=(0, 0, 0, 120))
        img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(14)))
        dd = ImageDraw.Draw(img)
        dd.rounded_rectangle((x, y, x + w, y + h), radius=26, fill=(255, 255, 255, 245))
        dd.rounded_rectangle((x, y, x + 12, y + h), radius=6, fill=cor + (255,))
        dd.text((x + 34, y + h * .18), titulo, font=fonte('semi', int(h * .17)), fill=(100, 116, 139))
        dd.text((x + 34, y + h * .46), valor, font=fonte('black', int(h * .26)), fill=(15, 23, 42))
    cw, ch = int(H * 1.05), int(H * .44)
    card(int(W * .6), int(H * .1), cw, ch, 'SOBRA PREVISTA', 'Automática', (54, 179, 126))
    card(int(W * .6) + int(cw * .55), int(H * .5), cw, ch, 'FILTRO MÊS E CONTA', 'Tudo atualiza', LIMA)
    # mini gráfico
    gx, gy, gw, gh = int(W * .6) + cw + int(H * .2), int(H * .1), int(H * .9), int(H * .36)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((gx, gy, gx + gw, gy + gh), radius=24, fill=(255, 255, 255, 30), outline=(255, 255, 255, 60), width=2)
    for i, (a, b) in enumerate([(.55, .4), (.7, .5), (.6, .62), (.85, .48), (.75, .55)]):
        bx = gx + gw * (.1 + i * .17)
        base = gy + gh * .86
        d.rounded_rectangle((bx, base - gh * .7 * a, bx + gw * .06, base), radius=5, fill=(54, 179, 126, 255))
        d.rounded_rectangle((bx + gw * .07, base - gh * .7 * b, bx + gw * .13, base), radius=5, fill=(224, 102, 47, 255))
    img.convert('RGB').save(caminho, optimize=True)


def selo(caminho, texto, cor_hex, w=260, h=64):
    """Pílula colorida (usada no 'Como usar')."""
    K = 2
    img = Image.new('RGBA', (w * K, h * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w * K - 1, h * K - 1), radius=h * K // 2, fill=hexrgb(cor_hex) + (255,))
    d.text((w * K / 2, h * K / 2), texto, font=fonte('bold', int(h * K * .4)), fill=ESCURO, anchor='mm')
    img.save(caminho)


def passo(caminho, numero, cor_hex, s=72):
    K = 2
    img = Image.new('RGBA', (s * K, s * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((0, 0, s * K - 1, s * K - 1), fill=hexrgb(cor_hex) + (255,))
    d.text((s * K / 2, s * K / 2 + 2), str(numero), font=fonte('black', int(s * K * .5)), fill=ESCURO, anchor='mm')
    img.save(caminho)


def icone_kpi(caminho, nome, cor_hex, s=56):
    """Ícone dos cartões do Painel: quadrado arredondado em tom claro com o desenho na cor."""
    K = 3
    cor = hexrgb(cor_hex)
    img = Image.new('RGBA', (s * K, s * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    claro = tuple(int(c + (255 - c) * .84) for c in cor)
    d.rounded_rectangle((0, 0, s * K - 1, s * K - 1), radius=int(s * K * .3), fill=claro + (255,))
    icone(d, nome, s * K * .2, s * K * .2, s * K * .6, cor + (255,), claro + (255,))
    img = img.resize((s, s), Image.LANCZOS)
    img.save(caminho)


def capa(caminho, W0=1240, H0=600):
    """Capa de abertura: marca, lista do que tem dentro e uma ilustração do painel."""
    K = 2
    W, H = W0 * K, H0 * K
    img = gradiente(W, H, (9, 14, 28), (20, 24, 56), (55, 40, 140)).convert('RGBA')
    brilho(img, int(W * .78), int(H * .35), int(H * .55), LIMA, 70)
    brilho(img, int(W * .95), int(H * .95), int(H * .5), (236, 72, 153), 90)
    brilho(img, int(W * .05), int(H * .05), int(H * .4), (54, 179, 126), 80)
    d = ImageDraw.Draw(img)
    for i in range(60):
        cx, cy = (i * 197) % W, (i * 331) % H
        d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=(255, 255, 255, 50))
    # marca
    s = int(H * .13)
    x0, y0 = int(W * .05), int(H * .08)
    d.rounded_rectangle((x0, y0, x0 + s, y0 + s), radius=int(s * .28), fill=LIMA + (255,))
    d.text((x0 + s / 2, y0 + s / 2), '$', font=fonte('black', int(s * .7)), fill=ESCURO, anchor='mm')
    d.text((x0 + s + 30, y0 - 6), 'Minhas Finanças', font=fonte('black', int(H * .078)), fill=(255, 255, 255))
    d.text((x0 + s + 34, y0 + s * .78), 'PLANILHA DE CONTROLE FINANCEIRO PESSOAL', font=fonte('bold', int(H * .028)), fill=LIMA)
    d.text((x0, int(H * .29)), 'Saiba quanto sobra no mês, quanto pode gastar', font=fonte('semi', int(H * .036)), fill=(226, 232, 240))
    d.text((x0, int(H * .29) + int(H * .05)), 'por dia e para onde vai o seu dinheiro.', font=fonte('semi', int(H * .036)), fill=(226, 232, 240))
    itens = [('painel', 'Painel dinâmico', '#C6F24E'), ('cartao', 'Cartões e faturas', '#8C78E8'), ('repetir', 'Contas fixas', '#F59E0B'),
             ('maleta', 'Previsão p/ autônomo', '#14B8A6'), ('alvo', 'Orçamento 50/30/20', '#E0662F'), ('cofrinho', 'Caixinhas e metas', '#36B37E'),
             ('corrente', 'Sair das dívidas', '#EF4444'), ('calendario', 'Calendário de gastos', '#3B82F6'), ('estrela', 'Nota de saúde financeira', '#EC4899')]
    ic = int(H * .062)
    for i, (nome, txt, cor) in enumerate(itens):
        col, lin = i % 2, i // 2
        if i == 8:
            col, lin = 0, 4
        ix = x0 + col * int(W * .21)
        iy = int(H * .47) + lin * int(H * .095)
        c = hexrgb(cor)
        d.rounded_rectangle((ix, iy, ix + ic, iy + ic), radius=int(ic * .3), fill=c + (255,))
        icone(d, nome, ix + ic * .17, iy + ic * .17, ic * .66, ESCURO + (255,), c + (255,))
        d.text((ix + ic + 18, iy + ic / 2), txt, font=fonte('semi', int(H * .03)), fill=(241, 245, 249), anchor='lm')
    # ilustração do painel (janela)
    px0, py0, pw, ph = int(W * .53), int(H * .12), int(W * .43), int(H * .72)
    sombra = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((px0 + 20, py0 + 34, px0 + pw + 20, py0 + ph + 34), radius=40, fill=(0, 0, 0, 150))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((px0, py0, px0 + pw, py0 + ph), radius=36, fill=(243, 245, 249, 255))
    d.rounded_rectangle((px0, py0, px0 + pw, py0 + 70), radius=36, fill=(15, 23, 42, 255))
    d.rectangle((px0, py0 + 40, px0 + pw, py0 + 70), fill=(15, 23, 42, 255))
    for i, c in enumerate([(239, 68, 68), (245, 158, 11), (34, 197, 94)]):
        d.ellipse((px0 + 30 + i * 34, py0 + 24, px0 + 52 + i * 34, py0 + 46), fill=c + (255,))
    d.text((px0 + pw / 2, py0 + 36), 'Painel · dezembro', font=fonte('semi', 26), fill=(203, 213, 225), anchor='mm')
    # cartões KPI
    kx, ky = px0 + 34, py0 + 100
    kw, kh = (pw - 34 * 2 - 3 * 22) / 4, 120
    kpis = [('ENTRADAS', 'R$ 4,4 mil', (22, 163, 74)), ('SAÍDAS', 'R$ 4,1 mil', (224, 102, 47)), ('SOBRA', 'R$ 7,0 mil', (77, 124, 15)), ('POR DIA', 'R$ 371', (13, 148, 136))]
    for i, (t, v, c) in enumerate(kpis):
        bx = kx + i * (kw + 22)
        d.rounded_rectangle((bx, ky, bx + kw, ky + kh), radius=18, fill=(255, 255, 255, 255))
        d.rounded_rectangle((bx, ky, bx + 10, ky + kh), radius=5, fill=c + (255,))
        d.text((bx + 26, ky + 22), t, font=fonte('bold', 20), fill=(100, 116, 139))
        d.text((bx + 26, ky + 56), v, font=fonte('black', 30), fill=c)
    # gráfico de barras
    gx, gy, gw, gh = kx, ky + kh + 26, pw * .56, ph - kh - 190
    d.rounded_rectangle((gx, gy, gx + gw, gy + gh), radius=18, fill=(255, 255, 255, 255))
    for i, (a, b) in enumerate([(.6, .45), (.7, .52), (.55, .6), (.8, .5), (.72, .66), (.9, .58)]):
        bx = gx + 30 + i * (gw - 50) / 6
        base = gy + gh - 34
        hh = min(gh - 80, 360)
        bw = (gw - 50) / 6 * .36
        d.rounded_rectangle((bx, base - hh * a, bx + bw, base), radius=6, fill=(54, 179, 126, 255))
        d.rounded_rectangle((bx + bw + 4, base - hh * b, bx + 2 * bw + 4, base), radius=6, fill=(224, 102, 47, 255))
    # velocímetro
    vx, vy, vw = gx + gw + 26, gy, pw - 34 * 2 - gw - 26
    d.rounded_rectangle((vx, vy, vx + vw, vy + gh), radius=18, fill=(255, 255, 255, 255))
    r = vw * .36
    cx, cy = vx + vw / 2, vy + gh * .58
    d.arc((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=(226, 232, 240), width=34)
    d.arc((cx - r, cy - r, cx + r, cy + r), 180, 180 + 180 * .72, fill=LIMA[:3] if False else (132, 204, 22), width=34)
    d.text((cx, cy - 26), '72', font=fonte('black', 64), fill=(15, 23, 42), anchor='mm')
    d.text((cx, cy + 34), 'Saúde: boa', font=fonte('bold', 24), fill=(77, 124, 15), anchor='mm')
    # selo
    sx, sy = px0 - 60, py0 + ph - 120
    d.rounded_rectangle((sx, sy, sx + 330, sy + 96), radius=48, fill=LIMA + (255,))
    d.text((sx + 165, sy + 48), '100% automático', font=fonte('black', 34), fill=ESCURO, anchor='mm')
    img.convert('RGB').save(caminho, optimize=True)
