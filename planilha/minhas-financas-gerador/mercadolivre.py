"""Fotos do anúncio no Mercado Livre (1200 x 1200). Uso: python3 mercadolivre.py <pasta_saida>"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
import imagens as I
import divulgacao as D

OUT = sys.argv[1] if len(sys.argv) > 1 else 'ml'
os.makedirs(OUT, exist_ok=True)
W = H = 1200
B, LIMA, CINZA, ESC = D.BRANCO, I.LIMA, D.CINZA, I.ESCURO
TOT = 10
# O Mercado Livre recusou o nome "Minhas Finanças": nas fotos aparece só uma descrição genérica.
# Para usar um nome seu: NOME="Seu Nome" python3 mercadolivre.py ...
NOME = os.environ.get('NOME', 'Planilha Financeira')

def marca(d, x, y, tam=40, centro=False):
    f = I.fonte('black', int(tam * .8))
    larg = tam + 16 + d.textlength(NOME, font=f)
    if centro:
        x -= larg / 2
    d.rounded_rectangle((x, y, x + tam, y + tam), radius=tam * .28, fill=LIMA)
    d.text((x + tam / 2, y + tam / 2), '$', font=I.fonte('black', int(tam * .72)), fill=ESC, anchor='mm')
    d.text((x + tam + 16, y + tam / 2), NOME, font=f, fill=B, anchor='lm')
D.marca = marca
# topo do Painel sem o banner com o nome
D.C_TOPO = D.corte(0.158, .06, .995, .372)

def salvar(img, nome):
    img.convert('RGB').save(f'{OUT}/{nome}', quality=95)
    print(nome)

def caber(fotos, largura, alt_max, gap=26):
    """Escala a lista de fotos para caber na largura e altura disponíveis."""
    alt = sum(f.size[1] * largura / f.size[0] for f in fotos) + gap * (len(fotos) - 1)
    return largura if alt <= alt_max else int(largura * (alt_max - gap * (len(fotos) - 1)) / (alt - gap * (len(fotos) - 1)))

def slide(n, linhas, sub, fotos, nome, selos=(), largura=1060, glow=None, tam=78):
    img = D.fundo(W, H, *(glow or ())); d = ImageDraw.Draw(img)
    D.marca(d, 70, 64, 46)
    d.text((W - 64, 70), f'{n}/{TOT}', font=I.fonte('bold', 26), fill=CINZA, anchor='ra')
    y = D.texto(d, (70, 160), linhas, tam)
    y = D.texto(d, (70, y + 8), [[(s, CINZA)] for s in sub], 36, 'semi', 1.28)
    fotos = fotos if isinstance(fotos, list) else [fotos]
    sel_h = 90 if selos else 0
    disp = H - 100 - (y + 30)
    lw = caber(fotos, largura, disp - sel_h)
    alt = sum(f.size[1] * lw / f.size[0] for f in fotos) + 26 * (len(fotos) - 1) + sel_h
    yb = y + 30 + max(0, (disp - alt) / 2) - 26
    for f in fotos:
        _, yb = D.colar(img, f, (W - lw) / 2, yb + 26, w=lw)
    d = ImageDraw.Draw(img)
    if selos:
        f = I.fonte('bold', 28)
        tot = sum(d.textlength(s, font=f) + 44 for s in selos) + 16 * (len(selos) - 1)
        xx = (W - tot) / 2
        for s in selos:
            xx, _ = D.pilula(d, (xx, yb + 44), s, 28, fundo_=(44, 52, 96, 255), cor=B, pad=(22, 12))
            xx += 16
    D.rodape(d, W, H + 10)
    salvar(img, nome)

# 1 · capa: só o produto, fundo branco, sem textos ou etiquetas (regra da foto principal do Mercado Livre)
def capa():
    """Capa do Mercado Livre: só o produto (notebook com a planilha), fundo branco liso, sem textos nem etiquetas."""
    img = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    tela = D.corte(0.158, .1575, .995, .372)  # números e gráficos do Painel
    # completa as bordas com a cor de fundo do Painel até a proporção da tela do notebook (sem cortar nada)
    tw, th = tela.size
    alvo = 1 / .62
    nw = max(tw, int(th * alvo)) + 80
    nh = int(nw / alvo)
    fundo_p = tela.getpixel((5, th // 2))
    pad = Image.new('RGB', (nw, nh), fundo_p)
    pad.paste(tela, ((nw - tw) // 2, (nh - th) // 2))
    tela = pad
    w = 1080
    alt = int((w - 2 * int(w * .025)) * .62) + 2 * int(w * .025) + int(w * .045)
    D.notebook(img, tela, W / 2, (H - alt) // 2 - 10, w)
    salvar(img, '01-capa.jpg')

# 2 · chamada
def chamada():
    img = D.fundo(W, H); d = ImageDraw.Draw(img)
    D.marca(d, 70, 64, 46)
    d.text((W - 64, 70), f'2/{TOT}', font=I.fonte('bold', 26), fill=CINZA, anchor='ra')
    y = D.texto(d, (70, 160), [[('Descubra quanto', B)], [('vai ', B), ('sobrar', LIMA), (' no fim', B)], [('do mês.', B)]], 92)
    y = D.texto(d, (70, y + 10), [[('Planilha de controle financeiro para Excel.', CINZA)]], 38, 'semi')
    base = D.notebook(img, D.C_TOPO, W / 2, y + 40, 720)
    d = ImageDraw.Draw(img)
    D.pilula(d, (W / 2, base + 34), 'PLANILHA 100% AUTOMÁTICA', 34, centro=True, pad=(36, 16))
    salvar(img, '02-chamada.jpg')

# 9 · lista do que faz
def lista():
    img = D.fundo(W, H, (236, 72, 153)); d = ImageDraw.Draw(img)
    D.marca(d, 70, 64, 46)
    d.text((W - 64, 70), f'9/{TOT}', font=I.fonte('bold', 26), fill=CINZA, anchor='ra')
    y = D.texto(d, (70, 160), [[('Tudo isso em', B)], [('uma planilha só', LIMA)]], 84)
    itens = ['Painel que muda com o mês e a conta', 'Sobra prevista e quanto gastar por dia', 'Cartões: fatura e parcelas automáticas',
             'Contas fixas com aviso do que falta', 'Previsão de renda para autônomo', 'Orçamento e regra 50/30/20',
             'Caixinhas para seus objetivos', 'Plano para sair das dívidas', 'Nota de saúde financeira de 0 a 100',
             'Calendário de gastos e resumo do ano']
    y += 40
    for t in itens:
        D.check(d, 90, y, t, 38); y += 70
    D.rodape(d, W, H + 10)
    salvar(img, '09-tudo-em-uma.jpg')

# 10 · o que você recebe
def recebe():
    img = D.fundo(W, H, LIMA, (20, 184, 166)); d = ImageDraw.Draw(img)
    D.marca(d, 70, 64, 46)
    d.text((W - 64, 70), f'10/{TOT}', font=I.fonte('bold', 26), fill=CINZA, anchor='ra')
    y = D.texto(d, (70, 160), [[('O que você ', B), ('recebe', LIMA)]], 84)
    cards = [('painel', '#C6F24E', 'Planilha com exemplo', 'Já preenchida, para ver funcionando'),
             ('lista', '#3B82F6', 'Planilha em branco', 'Pronta para colocar os seus dados'),
             ('livro', '#EC4899', 'Guia rápido em PDF', 'Comece em 5 minutos'),
             ('estrela', '#F59E0B', 'Guia ilustrado em PDF', 'Cada aba explicada em fotos')]
    y += 50
    for i, (ic, cor, t, s) in enumerate(cards):
        x = 70 + (i % 2) * 540
        yy = y + (i // 2) * 250
        d.rounded_rectangle((x, yy, x + 510, yy + 220), radius=30, fill=(30, 38, 72))
        c = I.hexrgb(cor)
        d.rounded_rectangle((x + 30, yy + 30, x + 120, yy + 120), radius=24, fill=c)
        I.icone(d, ic, x + 30 + 13, yy + 30 + 13, 64, ESC, c)
        d.text((x + 30, yy + 140), t, font=I.fonte('bold', 34), fill=B)
        d.text((x + 30, yy + 184), s, font=I.fonte('med', 23), fill=CINZA)
    y += 530
    for i, t in enumerate(['Microsoft Excel 2010 ou mais novo (Windows e Mac)', 'Só fórmulas, sem macros', 'Seus dados ficam no seu computador']):
        D.check(d, 90, y + i * 70, t, 36)
    d.text((W / 2, H - 70), 'Não funciona no Google Planilhas.', font=I.fonte('med', 26), fill=CINZA, anchor='mm')
    salvar(img, '10-o-que-recebe.jpg')

if __name__ == '__main__':
    capa()
    chamada()
    slide(3, [[('Mude o ', B), ('mês', LIMA), (': tudo', B)], [('atualiza sozinho', B)]],
          ['Entradas, saídas, sobra e gráficos na hora.'], [D.C_KPIS, D.C_GRAF], '03-painel.jpg',
          ('Sobra prevista', 'Pode gastar por dia', 'Faturas'))
    slide(4, [[('Sua ', B), ('nota', LIMA), (' de saúde', B)], [('financeira', B)]],
          ['De 0 a 100, com dica do que melhorar.'], D.C_SAUDE, '04-saude.jpg',
          ('Calendário de gastos', 'Nota de 0 a 100', 'Dica'), glow=(LIMA, (245, 158, 11)))
    slide(5, [[('Cartão de crédito', B)], [('sem ', B), ('surpresa', LIMA)]],
          ['Cada compra cai na fatura certa, até as parceladas.'], [D.T_CART, D.T_FAT], '05-cartoes.jpg',
          ('Limite usado', 'Melhor dia de compra', 'Próximas faturas'), glow=(LIMA, (140, 120, 232)))
    orc = D.shot('orcamento')
    w_, h_ = orc.size
    slide(6, [[('Orçamento ', B), ('50/30/20', LIMA)]],
          ['Limite por categoria e aviso quando passar.'], [orc.crop((0, int(h_ * .2), int(w_ * .68), int(h_ * .42))), orc.crop((0, int(h_ * .45), int(w_ * .9), int(h_ * .8)))], '06-orcamento.jpg',
          ('Dentro', 'Perto do limite', 'Estourou'), glow=(LIMA, (224, 102, 47)))
    slide(7, [[('Metas e dívidas', B)], [('sob ', B), ('controle', LIMA)]],
          ['Quanto guardar por mês e quando fica livre das dívidas.'], [D.C_CX, D.T_DIV], '07-metas-dividas.jpg',
          ('Reserva de emergência', 'Viagem', 'Sair das dívidas'), glow=(LIMA, (54, 179, 126)))
    slide(8, [[('Está gastando', B)], [('rápido ', LIMA), ('demais?', B)]],
          ['Ritmo do mês e do que entrou até o que sobrou.'], D.C_RITMO, '08-ritmo.jpg',
          ('Ritmo ideal', 'Alerta automático'), glow=(LIMA, (59, 130, 246)))
    lista()
    recebe()
