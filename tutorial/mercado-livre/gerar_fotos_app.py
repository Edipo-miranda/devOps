"""Fotos do anúncio do aplicativo de controle financeiro no Mercado Livre (1200 x 1200).
Usa os prints das telas do tutorial (dados de teste) e troca nomes de bancos reais por nomes genéricos.
Uso: python3 app_ml.py <pasta_prints> <pasta_saida>"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
import imagens as I
import divulgacao as D

SRC = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else 'app-ml'
os.makedirs(OUT, exist_ok=True)
W = H = 1200
B, LIMA, CINZA, ESC = D.BRANCO, I.LIMA, D.CINZA, I.ESCURO
TOT = 16
# Nome mostrado nas fotos e no vídeo. O Mercado Livre recusou "Minhas Finanças" (nome de marca/app existente),
# então o padrão é uma descrição genérica. Para usar um nome seu: NOME="Seu Nome" python3 app_ml.py ...
NOME = os.environ.get('NOME', 'Controle Financeiro')

def marca(d, x, y, tam=40, centro=False):
    f = I.fonte('black', int(tam * .8))
    larg = tam + 16 + d.textlength(NOME, font=f)
    if centro:
        x -= larg / 2
    d.rounded_rectangle((x, y, x + tam, y + tam), radius=tam * .28, fill=LIMA)
    d.text((x + tam / 2, y + tam / 2), '$', font=I.fonte('black', int(tam * .72)), fill=ESC, anchor='mm')
    d.text((x + tam + 16, y + tam / 2), NOME, font=f, fill=B, anchor='lm')
D.marca = marca

def tela(nome):
    return Image.open(os.path.join(SRC, nome)).convert('RGB')

def trocar_nome(im, caixa, x_amostra, novo, tam=30, clip_x=None, cor=(255, 255, 255), peso='bold', cx=None):
    """Cobre o texto da caixa com a cor do fundo da mesma linha e escreve o nome genérico."""
    x0, y0, x1, y1 = caixa
    px = im.load()
    d = ImageDraw.Draw(im)
    for y in range(y0, y1):
        d.line([(x0, y), (x1, y)], fill=px[x_amostra, y])
    camada = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(camada).text((cx if cx else x0 + 6, (y0 + y1) / 2), novo, font=I.fonte(peso, tam), fill=cor + (255,), anchor='mm' if cx else 'lm')
    if clip_x:
        ImageDraw.Draw(camada).rectangle((clip_x, 0, im.size[0], im.size[1]), fill=(0, 0, 0, 0))
    base = im.convert('RGBA'); base.alpha_composite(camada)
    return base.convert('RGB')

def falar_tela():
    im = tela('04-falar.png')
    im = trocar_nome(im, (446, 1316, 680, 1356), 438, 'táxi 25 no cartão', 24, cor=(212, 212, 218), peso='med', cx=560)
    im = trocar_nome(im, (440, 1396, 694, 1436), 432, 'lanche 45,90 ontem', 24, cor=(212, 212, 218), peso='med', cx=563)
    return im

def orcamento_tela():
    im = tela('13-orcamento.png')
    return trocar_nome(im, (140, 758, 260, 798), 300, 'Delivery', 28, peso='semi')

def lancar_tela():
    return trocar_nome(tela('03-lancar.png'), (58, 840, 560, 884), 600, 'Ex.: Mercado, táxi, conta de luz', 28, cor=(118, 118, 126), peso='med')

def avisos_tela():
    return trocar_nome(tela('15-avisos.png'), (160, 612, 640, 656), 690, 'Fatura Cartão Roxo vence em 4 dias', 26)

def backup_tela():
    return trocar_nome(tela('17-ajustes-avisos-backup.png'), (60, 902, 700, 938), 722, 'Guarde na nuvem ou no seu e-mail. Se algo', 26,
                       cor=(150, 150, 158), peso='med')

def ajustes_tela():
    return trocar_nome(tela('16-ajustes.png'), (158, 1068, 300, 1112), 330, 'Reserva', 28, peso='med')

def pdf_pagina1():
    im = tela('25-pdf-pagina-1.png')
    im = trocar_nome(im, (138, 88, 345, 114), 360, NOME.upper() + ' · RELATÓRIO' if os.environ.get('NOME') else 'RELATÓRIO FINANCEIRO',
                     12, cor=(171, 170, 176), peso='med')
    return trocar_nome(im, (50, 1238, 480, 1262), 600, 'Julho a Dezembro de 2026 · gerado em 06/12/2026 às 02:17', 11,
                       cor=(107, 107, 128), peso='med')

def cartoes():
    im = tela('06-cartoes.png')
    im = trocar_nome(im, (66, 318, 205, 368), 230, 'Cartão Roxo')
    im = trocar_nome(im, (634, 318, 746, 368), 742, 'Cartão Laranja', clip_x=747)
    return im

def celular(img, foto, cx, y, h, corte=(0, 1)):
    """Desenha um celular com a tela. h = altura do aparelho. Retorna a caixa."""
    a, b = corte
    fw, fh = foto.size
    f = foto.crop((0, int(fh * a), fw, int(fh * b)))
    h = int(h); y = int(y)
    borda = int(h * .022)
    sh = h - 2 * borda
    sw = int(sh * f.size[0] / f.size[1])
    w = sw + 2 * borda
    x = int(cx - w / 2)
    D.sombra(img, (x, y, x + w, y + h), int(w * .13), 170, 34, 30)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x, y, x + w, y + h), radius=int(w * .13), fill=(24, 26, 34, 255), outline=(70, 76, 92, 255), width=3)
    f = f.resize((sw, sh), Image.LANCZOS)
    m = Image.new('L', (sw, sh), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=int(w * .11), fill=255)
    img.paste(f, (x + borda, y + borda), m)
    if a == 0:  # câmera
        d.rounded_rectangle((x + w / 2 - w * .09, y + borda + 8, x + w / 2 + w * .09, y + borda + 8 + w * .05), radius=20, fill=(10, 10, 14, 255))
    return x, y, x + w, y + h

def topo(img, n, linhas, sub, tam=76):
    d = ImageDraw.Draw(img)
    D.marca(d, 70, 64, 46)
    d.text((W - 64, 70), f'{n}/{TOT}', font=I.fonte('bold', 26), fill=CINZA, anchor='ra')
    y = D.texto(d, (70, 156), linhas, tam)
    if sub:
        y = D.texto(d, (70, y + 6), [[(s, CINZA)] for s in sub], 34, 'semi', 1.25)
    return y

def selo(d, xy, txt, tam=28, centro=False, cor=(44, 52, 96, 255), tcor=B):
    return D.pilula(d, xy, txt, tam, fundo_=cor, cor=tcor, centro=centro, pad=(22, 12))

def salvar(img, nome):
    img.convert('RGB').save(f'{OUT}/{nome}', quality=95)
    print(nome)

# 1 · capa (fundo claro, sem texto)
def capa():
    img = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(g)
    dg.ellipse((180, 220, 1020, 1060), fill=(222, 247, 160, 255))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    celular(img, tela('01-inicio.png'), 300, 230, 860)
    celular(img, tela('07-metas.png'), 900, 230, 860)
    celular(img, tela('12-painel.png'), 600, 120, 980)
    salvar(img, '01-capa.jpg')

def chamada():
    img = D.fundo(W, H); d = ImageDraw.Draw(img)
    y = topo(img, 2, [[('Seu dinheiro', B)], [('no controle,', LIMA)], [('no celular.', B)]], None, 84)
    itens = ['Quanto sobra no mês', 'Quanto pode gastar por dia', 'Fale o gasto e o app lança', 'Avisos de contas a vencer',
             'Cartões, metas e dívidas']
    yy = y + 50
    for t in itens:
        D.check(d, 70, yy, t, 34); yy += 70
    celular(img, tela('01-inicio.png'), 900, 250, 900)
    d = ImageDraw.Draw(img)
    selo(d, (70, yy + 40), 'CELULAR E COMPUTADOR', 30, cor=LIMA + (255,), tcor=ESC)
    salvar(img, '02-chamada.jpg')

def falar():
    img = D.fundo(W, H, LIMA, (124, 92, 255)); d = ImageDraw.Draw(img)
    y = topo(img, 3, [[('Fale o gasto.', B)], [('O app ', B), ('lança', LIMA), (' pra você.', B)]], ['Sem digitar valor, categoria e conta.'])
    celular(img, falar_tela(), 900, y + 40, H - y - 70, (0.2, 1))
    d = ImageDraw.Draw(img)
    frases = ['“gastei 50 no mercado no cartão”', '“lanche 45,90 ontem”', '“recebi 3000 de salário”', '“tênis 300 em 3x no cartão”']
    yy = y + 110
    for i, t in enumerate(frases):
        f = I.fonte('bold', 30)
        tw = d.textlength(t, font=f)
        x = 70
        d.rounded_rectangle((x, yy, x + tw + 60, yy + 78), radius=30, fill=(255, 255, 255, 255))
        d.polygon([(x + 40, yy + 76), (x + 70, yy + 76), (x + 34, yy + 102)], fill=(255, 255, 255, 255))
        d.text((x + 30, yy + 39), t, font=f, fill=ESC, anchor='lm')
        yy += 150
    salvar(img, '03-falar.jpg')

def duas(n, linhas, sub, a, b, nome, selos=(), glow=None, corte_a=(0, 1), corte_b=(0, 1)):
    img = D.fundo(W, H, *(glow or ())); d = ImageDraw.Draw(img)
    y = topo(img, n, linhas, sub)
    alt = H - y - 60 - (90 if selos else 0)
    celular(img, a, 380, y + 40, alt, corte_a)
    celular(img, b, 820, y + 40 + 40, alt - 40, corte_b)
    d = ImageDraw.Draw(img)
    if selos:
        f = I.fonte('bold', 28)
        tot = sum(d.textlength(s, font=f) + 44 for s in selos) + 16 * (len(selos) - 1)
        xx = (W - tot) / 2
        for s in selos:
            xx, _ = selo(d, (xx, H - 110), s); xx += 16
    salvar(img, nome)

def uma(n, linhas, sub, a, nome, lado, glow=None, corte=(0, 1)):
    """Um celular de um lado e selos com destaques do outro."""
    img = D.fundo(W, H, *(glow or ())); d = ImageDraw.Draw(img)
    y = topo(img, n, linhas, sub)
    alt = H - y - 70
    razao = a.size[0] / (a.size[1] * (corte[1] - corte[0]))
    alt = min(alt, int(500 / razao))
    w = alt * razao
    celular(img, a, W - 60 - w / 2, y + 40 + (H - y - 70 - alt) // 2, alt, corte)
    d = ImageDraw.Draw(img)
    yy = y + 90
    for t in lado:
        D.check(d, 60, yy, t, 31); yy += 74
    salvar(img, nome)

def relatorio():
    img = D.fundo(W, H, LIMA, (236, 72, 153)); d = ImageDraw.Draw(img)
    y = topo(img, 9, [[('Relatório em ', B), ('PDF', LIMA)]], ['Do mês, de vários meses ou do ano,', 'com análise do que dá para melhorar.'])
    pdf = pdf_pagina1()
    pw = 560; ph = int(pdf.size[1] * pw / pdf.size[0])
    D.colar(img, pdf, 560, y + 50, w=pw, raio=14, borda=False)
    celular(img, tela('19-relatorio.png'), 330, y + 30, H - y - 60)
    salvar(img, '09-relatorio-pdf.jpg')

def tudo():
    img = D.fundo(W, H, (236, 72, 153)); d = ImageDraw.Draw(img)
    y = topo(img, 10, [[('Tudo isso em', B)], [('um app só', LIMA)]], None, 84)
    itens = ['Início com sobra do mês e gasto por dia', 'Lançar falando ou digitando', 'Extrato com busca e filtros',
             'Cartões: faturas e parcelas', 'Contas fixas lançadas sozinhas', 'Orçamento por categoria',
             'Caixinhas, planos e sair das dívidas', 'Painel, retrospectiva e relatório em PDF', 'Avisos de contas a vencer']
    yy = y + 40
    for t in itens:
        D.check(d, 80, yy, t, 36); yy += 70
    d.text((W / 2, H - 60), 'Cada pessoa entra com o próprio e-mail e senha.', font=I.fonte('med', 26), fill=CINZA, anchor='mm')
    salvar(img, '10-tudo-em-um-app.jpg')

if __name__ == '__main__':
    capa()
    chamada()
    falar()
    duas(4, [[('Veja ', B), ('para onde', LIMA)], [('vai seu dinheiro', B)]], None,
         tela('12-painel.png'), tela('14-retrospectiva.png'), '04-painel.jpg', ('Sobrou no mês', 'Entradas x saídas', 'Retrospectiva'),
         glow=(LIMA, (20, 184, 166)))
    uma(5, [[('Cartão de crédito', B)], [('sem ', B), ('susto', LIMA)]], ['Fatura de cada mês e parcelas automáticas.'],
        cartoes(), '05-cartoes.jpg', ['Fatura do mês', 'Parcelas nas faturas certas', 'Limite livre', 'Próximas faturas',
                                      'Pagar fatura com 1 toque'], glow=(LIMA, (140, 120, 232)))
    duas(6, [[('Orçamento e', B)], [('contas fixas', LIMA)]], None,
         orcamento_tela(), tela('18-fixas.png'), '06-orcamento-fixas.jpg', ('Limite por categoria', 'Lançadas sozinhas'),
         glow=(LIMA, (224, 102, 47)))
    uma(7, [[('Descubra o dia', B)], [('em que fica ', B), ('livre', LIMA)], [('das dívidas', B)]], None,
        tela('08-dividas.png'), '07-dividas.jpg', ['Dia da Liberdade', 'Quanto deve e paga por mês', 'Juros do mês',
                                                   'Ordem certa de pagar'], glow=(LIMA, (220, 38, 38)))
    duas(8, [[('Caixinhas e ', B), ('planos', LIMA)], [('para seus objetivos', B)]], None,
         tela('09-caixinhas.png'), tela('10-planos.png'), '08-caixinhas-planos.jpg', ('Reserva de emergência', 'Viagem', 'Trocar de carro'),
         glow=(LIMA, (54, 179, 126)))
    relatorio()
    tudo()
    uma(11, [[('Lance em ', B), ('segundos', LIMA)]], ['Gasto, recebimento ou transferência.'], lancar_tela(), '11-lancar.jpg',
        ['Despesa, receita ou transferência', 'Parcelas no cartão', 'Repetir todo mês', 'Guardar ou resgatar dinheiro'],
        glow=(LIMA, (59, 130, 246)), corte=(0.04, 1))
    duas(12, [[('Extrato e ', B), ('contas do mês', LIMA)]], ['Já pagou, falta pagar e tudo o que entrou e saiu.'],
         tela('05-extrato.png'), tela('02-inicio-metas.png'), '12-extrato-contas.jpg', ('Busca e filtros', 'Falta pagar', 'Falta receber'),
         glow=(LIMA, (20, 184, 166)))
    duas(13, [[('Avisos', LIMA), (' para não', B)], [('atrasar conta', B)]], ['Conta vencendo, fatura fechando e backup.'],
         avisos_tela(), backup_tela(), '13-avisos-backup.jpg', ('Aviso no celular', 'Backup', 'Extrato em planilha'),
         glow=(LIMA, (245, 158, 11)), corte_b=(0, .78))
    uma(14, [[('Juntar ou ', B), ('financiar?', LIMA)]], ['O app faz a conta para você decidir.'], tela('11-plano-caminhos.png'),
        '14-juntar-ou-financiar.jpg', ['Compara à vista e financiado', 'Mostra quanto paga de juros', 'Total que sai do bolso',
                                       'Parcela de cada caminho'], glow=(LIMA, (124, 92, 255)))
    img = D.fundo(W, H, LIMA, (236, 72, 153)); d = ImageDraw.Draw(img)
    y = topo(img, 15, [[('Relatório com ', B), ('gráficos', LIMA)]], ['Entradas e saídas, categorias e regra 50/30/20.'])
    D.colar(img, tela('25-pdf-pagina-2.png').crop((0, 0, 910, 700)), 520, y + 60, w=620, raio=14, borda=False)
    celular(img, tela('20-relatorio-pronto.png'), 330, y + 30, H - y - 60)
    salvar(img, '15-relatorio-graficos.jpg')
    uma(16, [[('Suas contas do ', B), ('seu jeito', LIMA)]], ['Conta corrente, dinheiro, poupança e cartões.'], ajustes_tela(),
        '16-contas.jpg', ['Saldo de cada conta', 'Ajuste o saldo com o banco', 'Contas fixas', 'Cartões de crédito',
                          'Instala na tela do celular'], glow=(LIMA, (59, 130, 246)), corte=(0, .74))
