"""Guia ilustrado em PDF (A4 deitado) com as fotos explicativas. Uso: python3 guia_fotos.py <pasta_fotos> <saida.pdf>"""
import os, sys, glob
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
D = '/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('S', D + 'DejaVuSans.ttf')); pdfmetrics.registerFont(TTFont('SB', D + 'DejaVuSans-Bold.ttf'))
pasta, saida = sys.argv[1], sys.argv[2]
fotos = sorted(glob.glob(os.path.join(pasta, '*.png')))
W, H = landscape(A4)
from PIL import Image
import tempfile
TMP = tempfile.mkdtemp()
def jpg(f):
    out = os.path.join(TMP, os.path.basename(f)[:-4] + '.jpg')
    Image.open(f).convert('RGB').save(out, quality=88)
    return out
c = canvas.Canvas(saida, pagesize=(W, H))
c.setTitle('Minhas Finanças – Guia ilustrado da planilha')
ESC, LIMA, CINZA = (11/255, 18/255, 32/255), (198/255, 242/255, 78/255), (.75, .78, .85)
def fundo():
    c.setFillColorRGB(*ESC); c.rect(0, 0, W, H, stroke=0, fill=1)
# capa
fundo()
c.setFillColorRGB(*LIMA); c.roundRect(50, H - 120, 64, 64, 14, stroke=0, fill=1)
c.setFillColorRGB(*ESC); c.setFont('SB', 40); c.drawCentredString(82, H - 103, '$')
c.setFillColorRGB(1, 1, 1); c.setFont('SB', 34); c.drawString(130, H - 92, 'Minhas Finanças')
c.setFillColorRGB(*LIMA); c.setFont('SB', 14); c.drawString(132, H - 114, 'GUIA ILUSTRADO DA PLANILHA')
c.setFillColorRGB(*CINZA); c.setFont('S', 13)
txt = ['Cada página mostra uma aba da planilha com números.', 'O número no print corresponde à explicação embaixo ou ao lado.',
       'Siga os passos na ordem: em 5 minutos a planilha está pronta.']
for i, t in enumerate(txt):
    c.drawString(52, H - 160 - i * 20, t)
c.setFillColorRGB(1, 1, 1); c.setFont('SB', 13); c.drawString(52, H - 240, 'Ordem recomendada')
nomes = ['Início', '1 · Categorias (opcional)', '2 · Contas e saldos', '3 · Cartões de crédito', '4 · Contas fixas', '5 · Lançamentos',
         '6 · Previsão (autônomo)', '7 · Orçamento', '8 · Caixinhas', '9 · Dívidas', '10 a 14 · Painel', '15 · Resumo do ano']
c.setFont('S', 11.5)
for i, n in enumerate(nomes):
    col, lin = i // 6, i % 6
    c.setFillColorRGB(*LIMA); c.circle(58 + col * 190, H - 262 - lin * 19 + 4, 3, stroke=0, fill=1)
    c.setFillColorRGB(*CINZA); c.drawString(68 + col * 190, H - 262 - lin * 19, n)
iw = 380; ih = iw * 1080 / 1920
c.drawImage(jpg(fotos[0]), W - iw - 40, 62, iw, ih)
c.setFillColorRGB(*CINZA); c.setFont('S', 9)
c.drawString(52, 36, 'Planilha para Microsoft Excel 2010 ou mais novo (Windows e Mac). Não funciona no Google Planilhas. Dados dos prints são fictícios.')
c.showPage()
for i, f in enumerate(fotos, 1):
    fundo()
    iw = W - 40; ih = iw * 1080 / 1920
    c.drawImage(jpg(f), 20, (H - ih) / 2 + 8, iw, ih)
    c.setFillColorRGB(*CINZA); c.setFont('S', 8)
    c.drawRightString(W - 24, 18, f'Minhas Finanças · guia ilustrado · página {i + 1} de {len(fotos) + 1}')
    c.showPage()
c.save()
print(saida, len(fotos) + 1, 'páginas')
