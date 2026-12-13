"""Guia rápido (2 páginas A4) da planilha Minhas Finanças."""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from PIL import Image

SAIDA = sys.argv[1]
X = '/tmp/claude-0/s/014508290880/scratchpad/xl'
FD = '/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('R', FD + 'DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('B', FD + 'DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('I', FD + 'DejaVuSans.ttf'))
TINTA, SUAVE, LIMA, VERDE, BG = HexColor('#0F172A'), HexColor('#64748B'), HexColor('#C6F24E'), HexColor('#0D9488'), HexColor('#F3F5F9')
W, H = A4
M = 34
c = canvas.Canvas(SAIDA, pagesize=A4)
c.setTitle('Guia rápido · Planilha Minhas Finanças')

def quebrar(txt, fonte, tam, larg):
    """Quebra texto com trechos em **negrito**."""
    import re
    txt = re.sub(r'\*\*([,.;:)])', r'\1**', txt)
    partes = []
    for i, p in enumerate(txt.split('**')):
        for pal in p.split(' '):
            if pal:
                partes.append((pal, 'B' if i % 2 else fonte))
    linhas, atual, w = [], [], 0
    for pal, f in partes:
        pw = pdfmetrics.stringWidth(pal + ' ', f, tam)
        if w + pw > larg and atual:
            linhas.append(atual); atual, w = [], 0
        atual.append((pal, f)); w += pw
    if atual:
        linhas.append(atual)
    return linhas

def par(x, y, txt, larg, tam=8.6, fonte='R', cor=TINTA, entre=1.35):
    for linha in quebrar(txt, fonte, tam, larg):
        cx = x
        for pal, f in linha:
            c.setFont(f, tam); c.setFillColor(cor); c.drawString(cx, y, pal)
            cx += pdfmetrics.stringWidth(pal + ' ', f, tam)
        y -= tam * entre
    return y

def titulo(x, y, txt):
    c.setFont('B', 11); c.setFillColor(VERDE); c.drawString(x, y, txt)
    c.setStrokeColor(HexColor('#E2E8F0')); c.setLineWidth(.8); c.line(x, y - 4, x + 250, y - 4)
    return y - 18

def passo(x, y, n, txt, larg):
    c.setFillColor(VERDE); c.circle(x + 7, y + 3, 7, fill=1, stroke=0)
    c.setFillColor(HexColor('#FFFFFF')); c.setFont('B', 8); c.drawCentredString(x + 7, y, str(n))
    return par(x + 20, y, txt, larg - 20) - 4

def caixa(x, y, w, h, cor='#FEF9C3', borda='#FDE68A'):
    c.setFillColor(HexColor(cor)); c.setStrokeColor(HexColor(borda)); c.roundRect(x, y - h, w, h, 6, fill=1, stroke=1)

def foto(caminho, x, y, w):
    im = Image.open(caminho)
    h = w * im.size[1] / im.size[0]
    c.setStrokeColor(HexColor('#E2E8F0')); c.roundRect(x - 1, y - h - 1, w + 2, h + 2, 4, fill=0, stroke=1)
    c.drawImage(ImageReader(im), x, y - h, w, h)
    return y - h - 8

def cabecalho(sub):
    c.setFillColor(HexColor('#0B1220')); c.roundRect(M, H - M - 46, W - 2 * M, 46, 8, fill=1, stroke=0)
    c.setFillColor(LIMA); c.roundRect(M + 10, H - M - 38, 30, 30, 7, fill=1, stroke=0)
    c.setFillColor(TINTA); c.setFont('B', 18); c.drawCentredString(M + 25, H - M - 30, '$')
    c.setFillColor(HexColor('#FFFFFF')); c.setFont('B', 15); c.drawString(M + 50, H - M - 22, 'Guia rápido · Planilha Minhas Finanças')
    c.setFillColor(HexColor('#CBD5E1')); c.setFont('R', 8); c.drawString(M + 50, H - M - 35, sub)

COL = (W - 2 * M - 20) / 2
X1, X2 = M, M + COL + 20

# ------------------------------------------------------------------ página 1
cabecalho('Para Microsoft Excel 2010 ou mais novo (Windows e Mac) · sem macros · versão 1.0')
y = H - M - 70
y = titulo(X1, y, 'Qual arquivo usar?')
for i, (nome, txt) in enumerate([('Minhas-Financas-EXEMPLO', 'Vem com 6 meses de dados fictícios para você ver tudo funcionando. Use para treinar.'),
                                 ('Minhas-Financas-EM-BRANCO', 'Pronta para usar com as suas contas. É esta que você vai preencher.')]):
    x = X1 + i * (COL / 2 + 4)
    caixa(x, y, COL / 2 - 4, 62, '#F8FAFC', '#E2E8F0')
    c.setFont('B', 6.6); c.setFillColor(VERDE); c.drawString(x + 6, y - 13, nome)
    par(x + 8, y - 26, txt, COL / 2 - 20, 7.8)
y -= 74
caixa(X1, y, COL, 34)
par(X1 + 8, y - 13, 'Preencha só as **células amarelas**. As cinzas são automáticas (fórmulas). No Painel, escreva seu nome em **"Licenciado para"**.', COL - 16, 8)
y -= 50
y = titulo(X1, y, 'Primeira vez (nesta ordem)')
for i, t in enumerate(['**Contas:** nome, tipo (conta corrente, poupança, investimento, dinheiro) e o saldo de hoje.',
                       '**Cartões:** limite e os dias de fechamento e vencimento.',
                       '**Categorias:** já vêm prontas. Ajuste o limite por mês e, se for autônomo, marque "Entra na previsão" nas receitas variáveis.',
                       '**Contas fixas:** aluguel, luz, internet, salário… com o dia de vencimento.',
                       '**Caixinhas** e **Dívidas** (se tiver): meta e data, ou saldo, juros e parcela.']):
    y = passo(X1, y, i + 1, t, COL)
y -= 6
y = titulo(X1, y, 'No dia a dia')
for i, t in enumerate(['**Lançamentos:** uma linha por gasto ou recebimento. Escolha tipo, categoria e conta nas listas.',
                       '**Compra parcelada no cartão:** digite o valor TOTAL e o nº de parcelas. Cada parcela cai na fatura certa.',
                       '**Conta futura:** situação "A pagar" ou "A receber". Quando pagar ou receber, troque para "Pago" ou "Recebido".',
                       '**Pagou a fatura:** tipo "Pagamento de fatura", a conta de onde saiu e, em Destino, o cartão.',
                       '**Guardou dinheiro:** tipo "Transferência" para a poupança/investimento e escolha a caixinha.']):
    y = passo(X1, y, i + 1, t, COL)
# coluna 2: painel
y2 = H - M - 70
y2 = titulo(X2, y2, 'O Painel')
y2 = par(X2, y2, 'Escolha o **mês**, o **ano** e a **conta** no topo: todos os números, gráficos e alertas mudam na hora.', COL) - 6
y2 = foto(f'{X}/shots/c_kpis.png', X2, y2, COL)
for t in ['**Sobra prevista:** saldo de hoje + o que vai receber − contas, faturas e fixas que faltam.',
          '**Pode gastar por dia:** a sobra dividida pelos dias que faltam no mês.',
          '**Nota de saúde financeira (0 a 100):** soma de sobra do mês, reserva, dívidas, orçamento e contas em dia, com uma dica do que melhorar.',
          '**Calendário de gastos:** quanto mais vermelho o dia, mais você gastou nele.']:
    y2 = par(X2 + 8, y2, '•  ' + t, COL - 8, 8.2) - 3
y2 = foto(f'{X}/shots/c_saude.png', X2, y2 - 4, COL)
c.setFont('I', 7.5); c.setFillColor(SUAVE)
c.drawCentredString(W / 2, 22, 'Minhas Finanças · planilha de controle financeiro pessoal · página 1 de 2')
c.showPage()

# ------------------------------------------------------------------ página 2
cabecalho('Recursos de cada aba e dicas importantes')
y = H - M - 70
y = titulo(X1, y, 'Cartões')
y = par(X1, y, 'Compra feita **no dia do fechamento ou depois** vai para a fatura do mês seguinte. A aba mostra a fatura do mês, o limite usado, as **próximas 6 faturas** e o **melhor dia para comprar**. Acima de 80% do limite aparece um aviso.', COL) - 8
y = titulo(X1, y, 'Contas fixas')
y = par(X1, y, 'Lance com a **mesma descrição** da conta fixa (ex.: "Aluguel"). A situação muda sozinha para **"✔ Lançada"**. O que ainda falta lançar entra na sobra prevista.', COL) - 8
y = titulo(X1, y, 'Previsão (para autônomo)')
y = par(X1, y, 'Diga quanto espera receber por mês. Cada recebimento das categorias marcadas abate o que falta, e o que falta entra na sobra prevista. No fim do mês, feche: **"Fechado - recebi"** ou **"Fechado - não recebi"** (o que faltava deixa de contar). Depois de 3 meses a planilha sugere um valor mais realista.', COL) - 8
y = titulo(X1, y, 'Orçamento, Caixinhas e Dívidas')
for t in ['**Orçamento:** limite por categoria e a regra 50/30/20 (necessidades, desejos, poupança).',
          '**Caixinhas:** quanto guardar por mês para chegar na meta na data certa.',
          '**Dívidas:** quando termina de pagar, quanto vai pagar de juros e qual atacar primeiro (a de maior juros).']:
    y = par(X1 + 8, y, '•  ' + t, COL - 8, 8.4) - 3
y = foto(f'{X}/shots/c_caixinhas.png', X1, y - 6, COL)
y2 = H - M - 70
y2 = titulo(X2, y2, 'Dicas importantes')
for t in ['Feita para o **Microsoft Excel 2010 ou mais novo** (Windows e Mac). No celular, use o app Excel para consultar.',
          '**Não use no Google Planilhas:** as listas que dependem uma da outra, os ícones e alguns gráficos não funcionam lá.',
          '**Não apague as colunas cinzas** da aba Lançamentos (ficam agrupadas no botão + do topo): são as fórmulas.',
          'Para começar do zero a partir do exemplo, apague **só as células amarelas**.',
          '**Transferência** entre suas contas não é gasto. **Ajuste de saldo** serve para rendimento ou diferença no saldo.',
          'Datas futuras com "A pagar" aparecem nos alertas: **vence em até 3 dias** ou **atrasada**.',
          'Faça uma **cópia de segurança** de vez em quando (salve o arquivo com a data no nome).']:
    y2 = par(X2 + 8, y2, '•  ' + t, COL - 8, 8.4) - 4
y2 -= 4
y2 = titulo(X2, y2, 'Ritmo e cascata do mês')
y2 = foto(f'{X}/shots/c_ritmo.png', X2, y2, COL)
y2 = par(X2, y2, 'O **ritmo** compara o que você já gastou com o ideal para o seu orçamento. A **cascata** mostra o caminho: entrou → necessidades → desejos → sobrou.', COL, 8.2)
yb = min(y, y2) - 18
yb = titulo(X1, yb, 'Exemplo da aba Lançamentos')
lan = Image.open(f'{X}/shots/lancamentos.png')
lw, lh = lan.size
lan.crop((0, 0, int(lw * .83), lh)).save(f'{X}/shots/_lan.png')
foto(f'{X}/shots/_lan.png', X1, yb, W - 2 * M)
c.setFont('I', 7.5); c.setFillColor(SUAVE)
c.drawCentredString(W / 2, 22, 'Dúvidas? Fale com quem te vendeu a planilha. Os dados das imagens são fictícios. · página 2 de 2')
c.save()
print('ok', SAIDA)
