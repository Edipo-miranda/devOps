"""Peças de divulgação da planilha Minhas Finanças (feed, stories, loja)."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import imagens as I

BASE = '/tmp/claude-0/s/014508290880/scratchpad/xl'
SH = f'{BASE}/shots'
OUT = sys_out = os.environ.get('OUT', f'{BASE}/divulgacao')
os.makedirs(OUT, exist_ok=True)
LIMA, ESCURO = I.LIMA, I.ESCURO
BRANCO = (255, 255, 255)
CINZA = (203, 213, 225)

painel = Image.open(f'{SH}/painel-hd.png').convert('RGB')
PW, PH = painel.size
def corte(a, b, c, d):
    return painel.crop((int(PW * a), int(PH * b), int(PW * c), int(PH * d)))
C_KPIS = corte(.158, .085, .995, .204)
C_GRAF = corte(.158, .208, .995, .370)
C_SAUDE = corte(.158, .377, .995, .533)
C_RITMO = corte(.158, .537, .995, .700)
C_CX = corte(.158, .928, .995, .999)
C_TOPO = corte(0, 0, 1, .372)
def metade(im, lado):
    w, h = im.size
    return im.crop((0, 0, w // 2, h)) if lado == 0 else im.crop((w // 2, 0, w, h))

def shot(nome):
    return Image.open(f'{SH}/{nome}.png').convert('RGB')

def juntar(nome, y0, y1, faixas):
    """Monta uma tabela só com as colunas que interessam (faixas de x em fração)."""
    im = shot(nome)
    w, h = im.size
    partes = [im.crop((int(w * a), int(h * y0), int(w * b), int(h * y1))) for a, b in faixas]
    out = Image.new('RGB', (sum(p.size[0] for p in partes), partes[0].size[1]), 'white')
    x = 0
    for p in partes:
        out.paste(p, (x, 0)); x += p.size[0]
    return out

T_DIV = juntar('dividas', .49, .86, [(0, .135), (.235, .32), (.53, .6), (.8, 1)])
T_CART = juntar('cartoes', .2, .33, [(0, .115), (.33, .42), (.768, .925)])
T_FAT = juntar('cartoes', .645, .76, [(0, .425)])

# ------------------------------------------------------------------ peças básicas
def fundo(w, h, glow1=LIMA, glow2=(124, 92, 255)):
    img = I.gradiente(w, h, (9, 14, 28), (18, 22, 50), (40, 30, 100)).convert('RGBA')
    I.brilho(img, int(w * .85), int(h * .12), int(w * .45), glow1, 60)
    I.brilho(img, int(w * .1), int(h * .9), int(w * .5), glow2, 90)
    d = ImageDraw.Draw(img)
    for i in range(int(w * h / 26000)):
        cx, cy = (i * 197) % w, (i * 331 + i * i) % h
        d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=(255, 255, 255, 45))
    return img

def texto(d, xy, linhas, tam, peso='black', espaco=1.12, ancora='la'):
    """linhas: lista de listas de (texto, cor). Retorna y final."""
    x, y = xy
    f = I.fonte(peso, tam)
    for partes in linhas:
        larg = sum(d.textlength(t, font=f) for t, _ in partes)
        cx = x - larg / 2 if ancora == 'ma' else x
        for t, cor in partes:
            d.text((cx, y), t, font=f, fill=cor)
            cx += d.textlength(t, font=f)
        y += tam * espaco
    return y

def pilula(d, xy, txt, tam, fundo_=LIMA, cor=ESCURO, centro=False, pad=(28, 14)):
    f = I.fonte('bold', tam)
    w = d.textlength(txt, font=f) + pad[0] * 2
    h = tam + pad[1] * 2
    x, y = xy
    if centro:
        x -= w / 2
    d.rounded_rectangle((x, y, x + w, y + h), radius=h / 2, fill=fundo_)
    d.text((x + pad[0], y + h / 2), txt, font=f, fill=cor, anchor='lm')
    return x + w, y + h

def sombra(img, caixa, raio=28, forca=150, blur=30, desloc=24):
    s = Image.new('RGBA', img.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = caixa
    ImageDraw.Draw(s).rounded_rectangle((x0 + 8, y0 + desloc, x1 + 8, y1 + desloc), radius=raio, fill=(0, 0, 0, forca))
    img.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)))

def colar(img, foto, x, y, w=None, h=None, raio=24, borda=True):
    foto = foto.copy()
    if w and not h:
        h = int(foto.size[1] * w / foto.size[0])
    elif h and not w:
        w = int(foto.size[0] * h / foto.size[1])
    foto = foto.resize((int(w), int(h)), Image.LANCZOS)
    sombra(img, (x, y, x + w, y + h), raio)
    m = Image.new('L', foto.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=raio, fill=255)
    img.paste(foto, (int(x), int(y)), m)
    if borda:
        ImageDraw.Draw(img).rounded_rectangle((x, y, x + w, y + h), radius=raio, outline=(255, 255, 255, 90), width=3)
    return int(x + w), int(y + h)

def notebook(img, foto, cx, y, w):
    """Desenha um notebook com a foto na tela. Retorna o y da base."""
    d = ImageDraw.Draw(img)
    bez = int(w * .025)
    tela_w = w - 2 * bez
    tela_h = int(tela_w * .62)
    x = cx - w / 2
    sombra(img, (x, y, x + w, y + tela_h + 2 * bez), 30, 170, 40, 40)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x, y, x + w, y + tela_h + 2 * bez), radius=int(w * .03), fill=(28, 32, 44, 255))
    f = foto.copy()
    fw, fh = f.size
    alvo = tela_w / tela_h
    if fw / fh > alvo:
        nw = int(fh * alvo); f = f.crop(((fw - nw) // 2, 0, (fw - nw) // 2 + nw, fh))
    else:
        f = f.crop((0, 0, fw, int(fw / alvo)))
    f = f.resize((tela_w, tela_h), Image.LANCZOS)
    img.paste(f, (int(x + bez), int(y + bez)))
    base_y = y + tela_h + 2 * bez
    d.polygon([(x - w * .06, base_y + w * .035), (x + w * 1.06, base_y + w * .035), (x + w, base_y), (x, base_y)], fill=(165, 172, 186, 255))
    d.rounded_rectangle((x - w * .06, base_y + w * .03, x + w * 1.06, base_y + w * .045), radius=8, fill=(120, 128, 142, 255))
    d.rounded_rectangle((cx - w * .08, base_y, cx + w * .08, base_y + w * .012), radius=6, fill=(130, 138, 152, 255))
    return int(base_y + w * .045)

def check(d, x, y, txt, tam, cor=BRANCO):
    r = tam * .62
    d.ellipse((x, y + tam * .1, x + r * 2, y + tam * .1 + r * 2), fill=LIMA)
    d.line([(x + r * .55, y + tam * .1 + r), (x + r * .9, y + tam * .1 + r * 1.35), (x + r * 1.5, y + tam * .1 + r * .65)], fill=ESCURO, width=max(3, int(tam / 9)), joint='curve')
    d.text((x + r * 2 + tam * .45, y), txt, font=I.fonte('semi', tam), fill=cor)

def marca(d, x, y, tam=40, centro=False):
    f = I.fonte('black', int(tam * .8))
    larg = tam + 16 + d.textlength('Minhas Finanças', font=f)
    if centro:
        x -= larg / 2
    d.rounded_rectangle((x, y, x + tam, y + tam), radius=tam * .28, fill=LIMA)
    d.text((x + tam / 2, y + tam / 2), '$', font=I.fonte('black', int(tam * .72)), fill=ESCURO, anchor='mm')
    d.text((x + tam + 16, y + tam / 2), 'Minhas Finanças', font=f, fill=BRANCO, anchor='lm')

def rodape(d, w, h, txt='Planilha para Microsoft Excel · Windows e Mac'):
    d.text((w / 2, h - 56), txt, font=I.fonte('med', 26), fill=(148, 163, 184), anchor='mm')

def salvar(img, nome):
    img.convert('RGB').save(f'{OUT}/{nome}', quality=95)
    print(nome)

def numero(d, w, n, total):
    d.text((w - 60, 60), f'{n}/{total}', font=I.fonte('bold', 26), fill=(148, 163, 184), anchor='ra')

# ------------------------------------------------------------------ carrossel do feed (1080 x 1350)
W, H = 1080, 1350
TOT = 6

def slide1():
    img = fundo(W, H); d = ImageDraw.Draw(img)
    marca(d, 70, 70, 52)
    numero(d, W, 1, TOT)
    y = texto(d, (70, 180), [[('Descubra quanto', BRANCO)], [('vai ', BRANCO), ('sobrar', LIMA), (' no', BRANCO)], [('fim do mês.', BRANCO)]], 88)
    y = texto(d, (70, y + 14), [[('Antes do mês acabar.', CINZA)]], 40, 'semi')
    base = notebook(img, C_TOPO, W / 2, y + 50, 860)
    d = ImageDraw.Draw(img)
    pilula(d, (W / 2, base + 36), 'PLANILHA 100% AUTOMÁTICA', 32, centro=True)
    rodape(d, W, H)
    salvar(img, 'feed-01-capa.png')

def slide_foto(n, linhas, sub, foto, nome, selos=(), largura=960):
    img = fundo(W, H); d = ImageDraw.Draw(img)
    marca(d, 70, 70, 44)
    numero(d, W, n, TOT)
    y = texto(d, (70, 170), linhas, 74)
    y = texto(d, (70, y + 10), [[(s, CINZA)] for s in sub], 36, 'semi', 1.3)
    x0 = (W - largura) / 2
    yb = y + 10
    for f in (foto if isinstance(foto, list) else [foto]):
        _, yb = colar(img, f, x0, yb + 30, w=largura)
    d = ImageDraw.Draw(img)
    yy = yb + 40
    xx = 70
    for s in selos:
        xe, _ = pilula(d, (xx, yy), s, 28, fundo_=(44, 52, 96, 255), cor=BRANCO, pad=(22, 12))
        xx = xe + 16
        if xx > W - 250:
            xx, yy = 70, yy + 70
    rodape(d, W, H)
    salvar(img, nome)

def slide6():
    img = fundo(W, H, (236, 72, 153)); d = ImageDraw.Draw(img)
    marca(d, W / 2, 80, 56, centro=True)
    y = texto(d, (W / 2, 190), [[('Tudo isso em', BRANCO)], [('uma planilha só', LIMA)]], 80, ancora='ma')
    itens = ['Painel que muda com o mês e a conta', 'Sobra prevista e quanto gastar por dia', 'Cartões: fatura e parcelas automáticas',
             'Contas fixas com aviso do que falta', 'Previsão de renda para autônomo', 'Orçamento e regra 50/30/20',
             'Caixinhas para seus objetivos', 'Plano para sair das dívidas', 'Nota de saúde financeira (0 a 100)', 'Calendário de gastos e resumo do ano']
    y += 40
    for t in itens:
        check(d, 110, y, t, 38)
        y += 66
    pilula(d, (W / 2, y + 40), 'GARANTA A SUA  →', 44, centro=True, pad=(48, 22))
    d.text((W / 2, y + 170), 'Exemplo preenchido + versão em branco · sem macros', font=I.fonte('med', 28), fill=CINZA, anchor='mm')
    salvar(img, 'feed-06-chamada.png')

# ------------------------------------------------------------------ stories (1080 x 1920)
SW, SH_ = 1080, 1920

def story1():
    img = fundo(SW, SH_); d = ImageDraw.Draw(img)
    marca(d, SW / 2, 120, 60, centro=True)
    y = texto(d, (SW / 2, 260), [[('Você sabe quanto', BRANCO)], [('pode gastar', LIMA)], [('por dia?', BRANCO)]], 100, ancora='ma')
    y = texto(d, (SW / 2, y + 10), [[('A planilha calcula para você.', CINZA)]], 42, 'semi', ancora='ma')
    _, yb = colar(img, C_KPIS, 50, y + 60, w=SW - 100)
    _, yb = colar(img, C_SAUDE, 50, yb + 40, w=SW - 100)
    d = ImageDraw.Draw(img)
    pilula(d, (SW / 2, SH_ - 230), 'TOQUE NO LINK  →', 46, centro=True, pad=(50, 24))
    rodape(d, SW, SH_)
    salvar(img, 'story-01-pode-gastar.png')

def story2():
    img = fundo(SW, SH_, (54, 179, 126)); d = ImageDraw.Draw(img)
    marca(d, SW / 2, 120, 60, centro=True)
    y = texto(d, (SW / 2, 260), [[('Seu dinheiro', BRANCO)], [('organizado', LIMA), (' em', BRANCO)], [('5 minutos', BRANCO)]], 100, ancora='ma')
    passos = [('1', 'Cadastre contas e cartões'), ('2', 'Lance o que entra e o que sai'), ('3', 'O painel faz o resto')]
    y += 50
    for n, t in passos:
        d.ellipse((120, y, 210, y + 90), fill=LIMA)
        d.text((165, y + 45), n, font=I.fonte('black', 54), fill=ESCURO, anchor='mm')
        d.text((240, y + 45), t, font=I.fonte('bold', 46), fill=BRANCO, anchor='lm')
        y += 130
    base = notebook(img, painel.crop((0, 0, PW, int(PH * .21))), SW / 2, y + 30, 860)
    d = ImageDraw.Draw(img)
    pilula(d, (SW / 2, SH_ - 230), 'QUERO A PLANILHA  →', 46, centro=True, pad=(50, 24))
    rodape(d, SW, SH_)
    salvar(img, 'story-02-em-5-minutos.png')

def story3():
    img = fundo(SW, SH_, (236, 72, 153)); d = ImageDraw.Draw(img)
    marca(d, SW / 2, 120, 60, centro=True)
    y = texto(d, (SW / 2, 260), [[('Cartão sem', BRANCO)], [('susto', LIMA), (' na fatura', BRANCO)]], 100, ancora='ma')
    y = texto(d, (SW / 2, y + 10), [[('Compra parcelada cai sozinha', CINZA)], [('na fatura certa.', CINZA)]], 42, 'semi', 1.3, ancora='ma')
    cart = shot('cartoes')
    cw, ch = cart.size
    _, yb = colar(img, T_CART, 50, y + 60, w=SW - 100)
    _, yb = colar(img, T_FAT, 50, yb + 40, w=SW - 100)
    d = ImageDraw.Draw(img)
    yy = yb + 70
    for t in ['Limite usado e disponível', 'Próximas 6 faturas', 'Melhor dia para comprar', 'Aviso acima de 80% do limite']:
        check(d, 120, yy, t, 46)
        yy += 84
    pilula(d, (SW / 2, SH_ - 230), 'TOQUE NO LINK  →', 46, centro=True, pad=(50, 24))
    rodape(d, SW, SH_)
    salvar(img, 'story-03-cartao.png')

# ------------------------------------------------------------------ loja (capa 1280 x 720 e miniatura 1000 x 1000)
def loja():
    img = fundo(1280, 720); d = ImageDraw.Draw(img)
    marca(d, 60, 60, 54)
    y = texto(d, (60, 160), [[('Controle', BRANCO)], [('financeiro', BRANCO)], [('pessoal', LIMA)]], 76)
    pilula(d, (60, y + 30), 'PLANILHA EXCEL', 28)
    for i, t in enumerate(['Painel automático', 'Cartões e dívidas', 'Nota de 0 a 100']):
        check(d, 60, y + 120 + i * 52, t, 30)
    notebook(img, C_TOPO, 920, 140, 640)
    salvar(img, 'loja-capa-1280x720.png')
    img = fundo(1000, 1000); d = ImageDraw.Draw(img)
    marca(d, 500, 70, 56, centro=True)
    texto(d, (500, 170), [[('Planilha de', BRANCO)], [('controle financeiro', LIMA)]], 64, ancora='ma')
    base = notebook(img, C_TOPO, 500, 340, 720)
    d = ImageDraw.Draw(img)
    pilula(d, (500, base + 36), 'EXCEL · 100% AUTOMÁTICA', 30, centro=True)
    salvar(img, 'loja-miniatura-1000x1000.png')

if __name__ == '__main__':
    slide1()
    slide_foto(2, [[('Mude o ', BRANCO), ('mês', LIMA), (' ou a', BRANCO)], [('conta: ', BRANCO), ('tudo muda', LIMA)]],
               ['Entradas, saídas, sobra e gráficos', 'atualizam na hora.'], [C_KPIS, C_GRAF], 'feed-02-painel.png',
               ('Sobra prevista', 'Pode gastar por dia', 'Faturas'))
    slide_foto(3, [[('Sua ', BRANCO), ('nota', LIMA), (' de saúde', BRANCO)], [('financeira', BRANCO)]],
               ['De 0 a 100, com dica do que melhorar', 'o que falta para chegar lá.'], metade(C_SAUDE, 1), 'feed-03-saude.png',
               ('Reserva', 'Dívidas', 'Orçamento', 'Contas em dia'), largura=900)
    slide_foto(4, [[('Veja ', BRANCO), ('para onde', LIMA)], [('vai seu dinheiro', BRANCO)]],
               ['Cada categoria do mês, em um', 'gráfico que muda sozinho.'], metade(C_GRAF, 1), 'feed-04-graficos.png',
               largura=820)
    slide_foto(5, [[('Metas e dívidas', BRANCO)], [('sob ', BRANCO), ('controle', LIMA)]],
               ['Quanto guardar por mês em cada caixinha', 'e quando você fica livre das dívidas.'], [C_CX, T_DIV], 'feed-05-metas.png',
               ('Reserva de emergência', 'Viagem', 'IPVA'))
    slide6()
    story1(); story2(); story3()
    loja()
