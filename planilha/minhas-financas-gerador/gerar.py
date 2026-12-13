"""Planilha Minhas Finanças (Excel): exemplo preenchido e versão em branco.

Uso: python3 gerar.py <saida.xlsx> exemplo|branco
"""
import sys
import random
from datetime import date, timedelta
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.formatting.rule import CellIsRule, DataBarRule, FormulaRule, ColorScaleRule, IconSetRule
from openpyxl.drawing.spreadsheet_drawing import OneCellAnchor, AnchorMarker
from openpyxl.drawing.xdr import XDRPositiveSize2D
from openpyxl.utils.units import pixels_to_EMU
from openpyxl.utils import column_index_from_string
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.drawing.image import Image as XLImage
from openpyxl.chart import BarChart, DoughnutChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import DataPoint
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.comments import Comment
import imagens as IMG

SAIDA, MODO = sys.argv[1], sys.argv[2]
EXEMPLO = MODO == 'exemplo'
DIR = '/tmp/claude-0/s/014508290880/scratchpad/xl/img'
import os
os.makedirs(DIR, exist_ok=True)

# ------------------------------------------------------------------ estilo
FONTE = 'Arial'
C = dict(tinta='0F172A', suave='64748B', claro='94A3B8', linha='E2E8F0', fundo='F3F5F9', branco='FFFFFF', menu='0B1220', menu2='111A2E',
         lima='C6F24E', limaEsc='4D7C0F', verde='16A34A', verdeF='DCFCE7', vermelho='DC2626', vermelhoF='FEE2E2', ambar='D97706', ambarF='FEF3C7',
         azul='2563EB', azulF='DBEAFE', roxo='7C3AED', roxoF='EDE9FE', receita='36B37E', despesa='E0662F', input='FFFBEB')
MOEDA = '"R$" #,##0.00;[Red]-"R$" #,##0.00;"–"'
MOEDA0 = '"R$" #,##0;[Red]-"R$" #,##0;"–"'
DATA = 'dd/mm/yyyy'
MESF = 'mmm/yyyy'
PCT = '0%'
fill = lambda c: PatternFill('solid', fgColor=c)
fino = Side(style='thin', color=C['linha'])
BORDA = Border(bottom=fino)
CAIXA = Border(left=fino, right=fino, top=fino, bottom=fino)

def F(tam=10, cor=C['tinta'], negrito=False, it=False, nome=FONTE):
    return Font(name=nome, size=tam, color=cor, bold=negrito, italic=it)

def put(ws, ref, valor=None, tam=10, cor=C['tinta'], negrito=False, fundo=None, fmt=None, h=None, v='center', quebra=False, it=False, nome=FONTE, borda=None):
    c = ws[ref]
    if valor is not None:
        c.value = valor
    c.font = F(tam, cor, negrito, it, nome)
    if fundo:
        c.fill = fill(fundo)
    if fmt:
        c.number_format = fmt
    c.alignment = Alignment(horizontal=h, vertical=v, wrap_text=quebra)
    if borda:
        c.border = borda
    return c

def area(ws, faixa, fundo):
    for linha in ws[faixa]:
        for c in linha:
            c.fill = fill(fundo)

def nome(wb, n, ref):
    wb.defined_names[n] = DefinedName(n, attr_text=ref)

def q(aba):
    return "'" + aba + "'"

wb = Workbook()
wb.remove(wb.active)
ABAS = ['Início', 'Painel', 'Como usar', 'Lançamentos', 'Contas', 'Cartões', 'Contas fixas', 'Previsão', 'Orçamento', 'Caixinhas', 'Dívidas', 'Resumo do ano', 'Categorias', 'Listas', 'Cálculos']
W = {a: wb.create_sheet(a) for a in ABAS}
for a, ws in W.items():
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 90 if a == 'Painel' else 100
COR_ABA = {'Início': '0B1220', 'Painel': 'C6F24E', 'Como usar': '94A3B8', 'Lançamentos': 'C6F24E', 'Contas': '3B82F6', 'Cartões': '8C78E8', 'Contas fixas': 'F59E0B',
           'Previsão': '14B8A6', 'Orçamento': 'E0662F', 'Caixinhas': '36B37E', 'Dívidas': 'DC2626', 'Resumo do ano': '6366F1', 'Categorias': 'EC4899'}
for a, cor in COR_ABA.items():
    W[a].sheet_properties.tabColor = cor
W['Listas'].sheet_state = 'hidden'
W['Cálculos'].sheet_state = 'hidden'

# ------------------------------------------------------------------ tamanhos das tabelas
L0, L1 = 7, 2006           # Lançamentos
CT0, CT1 = 7, 26           # Contas
K0, K1 = 7, 16             # Cartões
G0, G1 = 7, 56             # Categorias
FX0, FX1 = 7, 56           # Contas fixas
X0, X1 = 7, 26             # Caixinhas
D0, D1 = 7, 26             # Dívidas
P0, P1 = 12, 47            # Previsão (36 meses)

LA = q('Lançamentos')
def lr(col):
    return f"{LA}!${col}${L0}:${col}${L1}"

COLS_L = dict(lData='B', lDesc='C', lTipo='D', lCat='E', lMeio='F', lDest='G', lParcIn='H', lValor='I', lSit='J', lCx='K', lObs='L',
              lMesRef='N', lAlerta='O', lCartao='P', lIni='Q', lNP='R', lVP='S', lFim='T', lConf='U', lGrupo='V', lGO='W', lGD='X', lPrev='Y', lRank='Z')
for n, col in COLS_L.items():
    nome(wb, n, lr(col))
nome(wb, 'cNome', f"Contas!$B${CT0}:$B${CT1}")
nome(wb, 'cTipo', f"Contas!$C${CT0}:$C${CT1}")
nome(wb, 'cSaldo', f"Contas!$G${CT0}:$G${CT1}")
nome(wb, 'cGrupo', f"Contas!$H${CT0}:$H${CT1}")
KA = q('Cartões')
nome(wb, 'kNome', f"{KA}!$B${K0}:$B${K1}")
nome(wb, 'kLimite', f"{KA}!$C${K0}:$C${K1}")
nome(wb, 'kFech', f"{KA}!$D${K0}:$D${K1}")
nome(wb, 'kVenc', f"{KA}!$E${K0}:$E${K1}")
nome(wb, 'kAberto', f"{KA}!$H${K0}:$H${K1}")
nome(wb, 'kPct', f"{KA}!$K${K0}:$K${K1}")
nome(wb, 'gNome', f"Categorias!$B${G0}:$B${G1}")
nome(wb, 'gTipo', f"Categorias!$C${G0}:$C${G1}")
nome(wb, 'gGrupo', f"Categorias!$D${G0}:$D${G1}")
nome(wb, 'gLimite', f"Categorias!$E${G0}:$E${G1}")
nome(wb, 'gPrev', f"Categorias!$F${G0}:$F${G1}")
nome(wb, 'gNumDesp', f"Categorias!$H${G0}:$H${G1}")
nome(wb, 'gNumRec', f"Categorias!$I${G0}:$I${G1}")
nome(wb, 'xNome', f"Caixinhas!$B${X0}:$B${X1}")
CA = q('Cálculos')
nome(wb, 'MesSel', f"{CA}!$B$2")
nome(wb, 'MesAtual', f"{CA}!$B$3")
nome(wb, 'FiltroConta', f"{CA}!$B$4")
nome(wb, 'FimMes', f"{CA}!$B$5")
nome(wb, 'DiasRest', f"{CA}!$B$6")
nome(wb, 'IniMesAtual', f"{CA}!$B$7")
nome(wb, 'IniSel', f"{CA}!$B$8")
nome(wb, 'FimSel', f"{CA}!$B$9")
FILTRO = '((FiltroConta="Todas as contas")+(lMeio=FiltroConta)>0)'

# ------------------------------------------------------------------ Listas (oculta)
LI = W['Listas']
listas = {
    'A': ('Tipos', ['Receita', 'Despesa', 'Transferência', 'Pagamento de fatura', 'Ajuste de saldo']),
    'B': ('Situação (despesa)', ['Pago', 'A pagar']),
    'C': ('Situação (receita)', ['Recebido', 'A receber']),
    'D': ('Tipos de conta', ['Conta corrente', 'Poupança', 'Investimento', 'Dinheiro']),
    'E': ('Grupos', ['Necessidades', 'Desejos', 'Poupança']),
    'F': ('Meses', ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']),
    'G': ('Meses curtos', ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']),
    'H': ('Anos', list(range(2024, 2036))),
    'I': ('Sim/Não', ['Sim', 'Não']),
    'J': ('Tipos de caixinha', ['Reserva de emergência', 'Objetivo', 'Conta anual']),
    'K': ('Fechamento', ['Aberto', 'Fechado - recebi', 'Fechado - não recebi']),
    'L': ('Tipo da fixa', ['Despesa', 'Receita']),
}
for col, (tit, itens) in listas.items():
    LI[f'{col}1'] = tit
    for i, v in enumerate(itens):
        LI[f'{col}{i + 2}'] = v
    nome(wb, 'lst_' + {'A': 'Tipos', 'B': 'SitDesp', 'C': 'SitRec', 'D': 'TipoConta', 'E': 'Grupo', 'F': 'Meses', 'G': 'MesCurto', 'H': 'Anos',
                       'I': 'SimNao', 'J': 'TipoCx', 'K': 'Fecho', 'L': 'TipoFixa'}[col], f"Listas!${col}$2:${col}${len(itens) + 1}")
# listas que mudam sozinhas (contas, cartões, categorias, caixinhas)
dinam = {'N': ('Meios (contas e cartões)', 'lst_Meios'), 'O': ('Contas', 'lst_Contas'), 'P': ('Cartões', 'lst_Cartoes'), 'Q': ('Categorias de despesa', 'lst_CatDesp'),
         'R': ('Categorias de receita', 'lst_CatRec'), 'S': ('Caixinhas', 'lst_Caixinhas'), 'T': ('Filtro do painel', 'lst_Filtro')}
NC = 'COUNTIF(cNome,"?*")'
NK = 'COUNTIF(kNome,"?*")'
for i in range(2, 62):
    k = i - 1
    LI[f'N{i}'] = f'=IF({k}<={NC},INDEX(cNome,{k}),IF({k}-{NC}<={NK},INDEX(kNome,{k}-{NC}),""))'
    LI[f'O{i}'] = f'=IF({k}<={NC},INDEX(cNome,{k}),"")'
    LI[f'P{i}'] = f'=IF({k}<={NK},INDEX(kNome,{k}),"")'
    LI[f'Q{i}'] = f'=IFERROR(INDEX(gNome,MATCH({k},gNumDesp,0)),"")'
    LI[f'R{i}'] = f'=IFERROR(INDEX(gNome,MATCH({k},gNumRec,0)),"")'
    LI[f'S{i}'] = f'=IF({k}<=COUNTIF(xNome,"?*"),INDEX(xNome,{k}),"")'
    LI[f'T{i}'] = '="Todas as contas"' if i == 2 else f'=N{i - 1}'
for col, (tit, n) in dinam.items():
    LI[f'{col}1'] = tit
    nome(wb, n, f'OFFSET(Listas!${col}$2,0,0,MAX(1,COUNTIF(Listas!${col}$2:${col}$61,"?*")),1)')

# ------------------------------------------------------------------ partes comuns das abas
LARG_PX = 1180

BANNERS = []

def topo(ws, aba, titulo, sub, icone, cor, linhas=3, alt=88, largura=LARG_PX):
    """O banner é desenhado no fim, com a largura exata das colunas da tabela."""
    BANNERS.append((ws, aba, titulo, sub, icone, cor, alt))
    for r in range(1, linhas + 1):
        ws.row_dimensions[r].height = alt * .75 / linhas
    ws.column_dimensions['A'].width = 1.5

def desenhar_banners():
    from openpyxl.utils import get_column_letter
    for ws, aba, titulo, sub, icone, cor, alt in BANNERS:
        ult = 2
        for c in range(2, 40):
            if ws.cell(6, c).value not in (None, '') or ws.cell(P0 - 1 if aba == 'Previsão' else 6, c).value not in (None, ''):
                ult = c
        if aba == 'Orçamento':
            ult = 10
        if aba == 'Como usar':
            ult = 4
        if aba == 'Resumo do ano':
            ult = 9
        px = sum((ws.column_dimensions[get_column_letter(c)].width or 8.43) * 7 + 5 for c in range(2, ult + 1))
        px = int(max(700, px))
        caminho = f'{DIR}/ban_{abs(hash(aba)) % 10**8}.png'
        IMG.banner(caminho, titulo, sub, icone, '#' + cor, px, alt)
        im = XLImage(caminho)
        im.width, im.height = px, alt
        ws.add_image(im, 'B1')

def links(ws, linha, col_ini='B'):
    """Atalhos para as outras abas (linha de botões)."""
    destinos = [('◀ Painel', 'Painel'), ('Lançamentos', 'Lançamentos'), ('Contas', 'Contas'), ('Cartões', 'Cartões'), ('Fixas', 'Contas fixas'),
                ('Previsão', 'Previsão'), ('Orçamento', 'Orçamento'), ('Caixinhas', 'Caixinhas'), ('Dívidas', 'Dívidas'), ('Ano', 'Resumo do ano')]
    ws.row_dimensions[linha].height = 22
    col = ord(col_ini)
    for i, (txt, aba) in enumerate(destinos):
        if aba == ws.title:
            continue
        ref = f'{chr(col)}{linha}'
        put(ws, ref, f'=HYPERLINK("#{q(aba)}!A1","{txt}")', 9, C['tinta'] if i else C['menu'], True, C['lima'] if i == 0 else 'E8ECF3', h='center')
        col += 1
        if col > ord('Z'):
            break

def cabecalho(ws, linha, cols, nomes, larguras=None, fundo=C['tinta'], cor=C['branco'], alt=30):
    ws.row_dimensions[linha].height = alt
    for i, (col, txt) in enumerate(zip(cols, nomes)):
        put(ws, f'{col}{linha}', txt, 9, cor, True, fundo, h='center', quebra=True)
        if larguras:
            ws.column_dimensions[col].width = larguras[i]

def zebra(ws, faixa_cols, r0, r1, entrada=True):
    for r in range(r0, r1 + 1):
        for col in faixa_cols:
            c = ws[f'{col}{r}']
            c.font = F(10)
            c.border = BORDA
            c.alignment = Alignment(vertical='center')
            if entrada:
                c.fill = fill(C['input'] if r % 2 else 'FFFDF5')

def calc_cols(ws, cols, r0, r1):
    for r in range(r0, r1 + 1):
        for col in cols:
            c = ws[f'{col}{r}']
            c.font = F(10, C['tinta'])
            c.fill = fill('F8FAFC')
            c.border = BORDA
            c.alignment = Alignment(vertical='center')

def legenda(ws, ref, texto, largura_merge=None):
    put(ws, ref, texto, 9, C['suave'], it=True, h='left', quebra=False)
    if largura_merge:
        ws.merge_cells(f'{ref}:{largura_merge}')

def dv(ws, formula, faixa, tipo='list', msg=None, **kw):
    d = DataValidation(type=tipo, formula1=formula, allow_blank=True, **kw)
    if msg:
        d.error, d.errorTitle, d.showErrorMessage = msg, 'Valor inválido', True
    else:
        d.showErrorMessage = False
    ws.add_data_validation(d)
    d.add(faixa)

# ================================================================== Cálculos (oculta)
CL = W['Cálculos']
put(CL, 'A1', 'Cálculos do painel (não editar)', 11, negrito=True)
CL['A2'], CL['B2'] = 'Mês escolhido (índice)', '=Painel!$H$6*12+MATCH(Painel!$E$6,lst_Meses,0)-1'
CL['A3'], CL['B3'] = 'Mês atual (índice)', '=YEAR(TODAY())*12+MONTH(TODAY())-1'
CL['A4'], CL['B4'] = 'Filtro de conta', '=IF(Painel!$K$6="","Todas as contas",Painel!$K$6)'
CL['A5'], CL['B5'] = 'Fim do mês atual', '=EOMONTH(TODAY(),0)'
CL['A6'], CL['B6'] = 'Dias até o fim do mês', '=FimMes-TODAY()+1'
CL['A7'], CL['B7'] = '1º dia do mês atual', '=DATE(YEAR(TODAY()),MONTH(TODAY()),1)'
CL['B5'].number_format = DATA
CL['A8'], CL['B8'] = '1º dia do mês escolhido', '=DATE(INT(MesSel/12),MOD(MesSel,12)+1,1)'
CL['A9'], CL['B9'] = 'Último dia do mês escolhido', '=EOMONTH(IniSel,0)'
CL['B8'].number_format = DATA
CL['B9'].number_format = DATA
CL['B7'].number_format = DATA
# série de 12 meses (termina no mês escolhido)
for i, h in enumerate(['Índice', 'Mês', 'Entradas', 'Saídas', 'Resultado', 'Guardado']):
    CL.cell(10, 2 + i, h)
CL['J10'], CL['K10'], CL['L10'], CL['M10'] = 'Índice', 'Mês', 'Previsto', 'Recebido'
for k in range(12):
    r = 11 + k
    CL[f'B{r}'] = f'=MesSel-11+{k}'
    CL[f'C{r}'] = f'=INDEX(lst_MesCurto,MOD(B{r},12)+1)&"/"&RIGHT(INT(B{r}/12),2)'
    CL[f'D{r}'] = f'=SUMPRODUCT((lTipo="Receita")*(lIni=B{r})*lVP*{FILTRO})'
    CL[f'E{r}'] = f'=SUMPRODUCT((lTipo="Despesa")*(lIni<=B{r})*(lFim>=B{r})*lVP*{FILTRO})'
    CL[f'F{r}'] = f'=D{r}-E{r}'
    CL[f'G{r}'] = f'=SUMPRODUCT((lTipo="Transferência")*(lIni=B{r})*lConf*lValor*((lGO<>"Guardado")*(lGD="Guardado")-(lGO="Guardado")*(lGD<>"Guardado")))'
    # previsão de autônomo: 12 meses terminando no mês atual
    CL[f'J{r}'] = f'=MesAtual-11+{k}'
    CL[f'K{r}'] = f'=INDEX(lst_MesCurto,MOD(J{r},12)+1)&"/"&RIGHT(INT(J{r}/12),2)'
    CL[f'L{r}'] = f"=SUMPRODUCT(({q('Previsão')}!$B${P0}:$B${P1}=DATE(INT(J{r}/12),MOD(J{r},12)+1,1))*{q('Previsão')}!$D${P0}:$D${P1})"
    CL[f'M{r}'] = f"=SUMPRODUCT(({q('Previsão')}!$B${P0}:$B${P1}=DATE(INT(J{r}/12),MOD(J{r},12)+1,1))*{q('Previsão')}!$E${P0}:$E${P1})"
for r in range(11, 23):
    for col in 'DEFGLM':
        CL[f'{col}{r}'].number_format = MOEDA
# números do mês escolhido
rotulos = {
    25: ('Recebido', '=SUMPRODUCT((lTipo="Receita")*(lIni=MesSel)*lConf*lValor*' + FILTRO + ')'),
    26: ('A receber', '=D22-B25'),
    27: ('No cartão', '=SUMPRODUCT((lTipo="Despesa")*(lCartao=1)*(lIni<=MesSel)*(lFim>=MesSel)*lVP*' + FILTRO + ')'),
    28: ('Despesas pagas fora do cartão', '=SUMPRODUCT((lTipo="Despesa")*(lCartao=0)*(lIni=MesSel)*lConf*lValor*' + FILTRO + ')'),
    29: ('Sobrou (% do que entrou)', '=IF(D22>0,F22/D22,0)'),
    30: ('Variação das saídas', '=IF(E21>0,E22/E21-1,0)'),
    # sobra prevista do mês atual (todas as contas)
    33: ('Saldo hoje (dia a dia)', '=SUMIF(cGrupo,"Dia a dia",cSaldo)'),
    34: ('A receber até o fim do mês', '=SUMPRODUCT((lTipo="Receita")*(lConf=0)*(lData<=FimMes)*(lGO="Dia a dia")*lValor)'),
    35: ('A pagar até o fim do mês', '=SUMPRODUCT((lTipo="Despesa")*(lConf=0)*(lCartao=0)*(lData<=FimMes)*lValor)'),
    36: ('Faturas em aberto', '=SUM(kAberto)'),
    37: ('Contas fixas ainda não lançadas (despesa)', f"=SUMIFS({q('Contas fixas')}!$K${FX0}:$K${FX1},{q('Contas fixas')}!$C${FX0}:$C${FX1},\"Despesa\")"),
    38: ('Contas fixas ainda não lançadas (receita)', f"=SUMIFS({q('Contas fixas')}!$K${FX0}:$K${FX1},{q('Contas fixas')}!$C${FX0}:$C${FX1},\"Receita\")"),
    39: ('Falta receber da previsão', f"=SUMIFS({q('Previsão')}!$G${P0}:$G${P1},{q('Previsão')}!$B${P0}:$B${P1},IniMesAtual)"),
    40: ('Sobra prevista', '=B33+B34+B38+B39-B35-B36-B37'),
    41: ('Pode gastar por dia', '=IF(B40>0,ROUNDDOWN(B40/DiasRest,2),0)'),
    42: ('Saldo guardado', '=SUMIF(cGrupo,"Guardado",cSaldo)'),
    43: ('Saldo total', '=SUM(cSaldo)'),
    44: ('Faturas do próximo mês', '=SUMPRODUCT((lTipo="Despesa")*(lCartao=1)*(lIni<=MesAtual+1)*(lFim>=MesAtual+1)*lVP)'),
}
for r, (t, f) in rotulos.items():
    CL[f'A{r}'], CL[f'B{r}'] = t, f
    CL[f'B{r}'].number_format = PCT if r in (29, 30) else MOEDA
# gastos por categoria no mês escolhido
CL['A49'] = 'Categorias no mês escolhido'
for i, h in enumerate(['Categoria', 'Tipo', 'Gasto', 'Chave', 'Grupo']):
    CL.cell(49, 2 + i, h)
for k in range(50):
    r = 50 + k
    g = G0 + k
    CL[f'B{r}'] = f'=IF(Categorias!$B${g}="","",Categorias!$B${g})'
    CL[f'C{r}'] = f'=Categorias!$C${g}'
    CL[f'D{r}'] = f'=IF(OR(B{r}="",C{r}<>"Despesa"),0,SUMPRODUCT((lTipo="Despesa")*(lCat=B{r})*(lIni<=MesSel)*(lFim>=MesSel)*lVP*{FILTRO}))'
    CL[f'E{r}'] = f'=IF(D{r}>0,D{r}+ROW()/1000000,0)'
    CL[f'F{r}'] = f'=Categorias!$D${g}'
CL['A101'] = 'Top 8 + outras (rosca)'
for k in range(8):
    r = 102 + k
    CL[f'B{r}'] = k + 1
    CL[f'C{r}'] = f'=IFERROR(LARGE($E$50:$E$99,B{r}),0)'
    CL[f'D{r}'] = f'=IF(C{r}>0,INDEX($B$50:$B$99,MATCH(C{r},$E$50:$E$99,0)),"")'
    CL[f'E{r}'] = f'=IF(C{r}>0,INDEX($D$50:$D$99,MATCH(C{r},$E$50:$E$99,0)),0)'
CL['D110'] = '=IF(E110>0,"Outras","")'
CL['E110'] = '=MAX(0,SUM($D$50:$D$99)-SUM(E102:E109))'
CL['E111'] = '=SUM(E102:E110)'
# 50/30/20
for i, (g, meta) in enumerate([('Necessidades', .5), ('Desejos', .3), ('Poupança', .2)]):
    r = 114 + i
    CL[f'B{r}'] = g
    CL[f'C{r}'] = f'=SUMIF($F$50:$F$99,B{r},$D$50:$D$99)' + ('+MAX(0,G22)' if g == 'Poupança' else '')
    CL[f'D{r}'] = f'=IF($D$22>0,C{r}/$D$22,0)'
    CL[f'E{r}'] = meta
    CL[f'F{r}'] = f'=$D$22*E{r}'
# contas por saldo (top 6)
for k in range(20):
    r = 120 + k
    CL[f'B{r}'] = f'=IF(Contas!$B${CT0 + k}="","",Contas!$B${CT0 + k})'
    CL[f'C{r}'] = f'=Contas!$G${CT0 + k}'
    CL[f'D{r}'] = f'=IF(B{r}="",-1E+15,C{r}+ROW()/1000000)'
    CL[f'E{r}'] = f'=Contas!$H${CT0 + k}'
CL.column_dimensions['A'].width = 36
CL.column_dimensions['B'].width = 18

# ================================================================== Categorias
CG = W['Categorias']
topo(CG, 'Categorias', 'Categorias', 'Edite os nomes, o grupo da regra 50/30/20 e o limite de gasto de cada mês', 'tag', COR_ABA['Categorias'], largura=900)
links(CG, 4)
legenda(CG, 'B5', 'Células amarelas são para você preencher. Grupo e limite valem para o Orçamento; "Entra na previsão" marca as receitas variáveis (autônomo).', 'H5')
cabecalho(CG, 6, list('BCDEFGHI'), ['Categoria', 'Tipo', 'Grupo (50/30/20)', 'Limite por mês', 'Entra na previsão?', 'Gasto no mês do painel', 'nº desp.', 'nº rec.'],
          [28, 12, 18, 16, 16, 20, 7, 7])
zebra(CG, 'BCDEF', G0, G1)
calc_cols(CG, 'GHI', G0, G1)
for r in range(G0, G1 + 1):
    CG[f'E{r}'].number_format = MOEDA
    CG[f'G{r}'] = f'=IF(OR(B{r}="",C{r}<>"Despesa"),"",SUMPRODUCT((lTipo="Despesa")*(lCat=B{r})*(lIni<=MesSel)*(lFim>=MesSel)*lVP))'
    CG[f'G{r}'].number_format = MOEDA
    CG[f'H{r}'] = f'=IF(AND(B{r}<>"",C{r}="Despesa"),COUNTIFS($C${G0}:C{r},"Despesa",$B${G0}:B{r},"?*"),"")'
    CG[f'I{r}'] = f'=IF(AND(B{r}<>"",C{r}="Receita"),COUNTIFS($C${G0}:C{r},"Receita",$B${G0}:B{r},"?*"),"")'
    for col in 'HI':
        CG[f'{col}{r}'].font = F(8, C['claro'])
dv(CG, '=lst_TipoFixa', f'C{G0}:C{G1}', msg='Escolha Despesa ou Receita.')
dv(CG, '=lst_Grupo', f'D{G0}:D{G1}', msg='Escolha Necessidades, Desejos ou Poupança.')
dv(CG, '=lst_SimNao', f'F{G0}:F{G1}')
CATS = [
    ('Moradia', 'Despesa', 'Necessidades', 1500, ''), ('Mercado', 'Despesa', 'Necessidades', 1000, ''), ('Contas da casa', 'Despesa', 'Necessidades', 450, ''),
    ('Transporte', 'Despesa', 'Necessidades', 350, ''), ('Saúde', 'Despesa', 'Necessidades', 250, ''), ('Educação', 'Despesa', 'Necessidades', 200, ''),
    ('Dívidas e empréstimos', 'Despesa', 'Necessidades', None, ''), ('Imprevistos', 'Despesa', 'Necessidades', 200, ''),
    ('Restaurantes e delivery', 'Despesa', 'Desejos', 350, ''), ('Lazer', 'Despesa', 'Desejos', 250, ''), ('Compras', 'Despesa', 'Desejos', 400, ''),
    ('Assinaturas', 'Despesa', 'Desejos', 120, ''), ('Beleza e cuidados', 'Despesa', 'Desejos', 120, ''), ('Presentes', 'Despesa', 'Desejos', 150, ''),
    ('Outros gastos', 'Despesa', 'Desejos', 150, ''),
    ('Salário', 'Receita', '', None, 'Não'), ('Freelas e serviços', 'Receita', '', None, 'Sim'), ('Vendas', 'Receita', '', None, 'Sim'),
    ('Rendimentos', 'Receita', '', None, 'Não'), ('Outras receitas', 'Receita', '', None, 'Sim'),
]
for i, (n, t, g, lim, pv) in enumerate(CATS):
    r = G0 + i
    CG[f'B{r}'], CG[f'C{r}'] = n, t
    if g:
        CG[f'D{r}'] = g
    if lim:
        CG[f'E{r}'] = lim
    if pv:
        CG[f'F{r}'] = pv
CG.freeze_panes = 'C7'
CG.add_data_validation  # noqa

# ================================================================== Contas
CO = W['Contas']
topo(CO, 'Contas', 'Contas e saldos', 'Saldo de cada conta, separado em dia a dia e guardado', 'banco', COR_ABA['Contas'], largura=1000)
links(CO, 4)
legenda(CO, 'B5', 'Preencha o nome, o tipo e o saldo no dia em que começou a usar a planilha. O resto é automático.', 'J5')
cabecalho(CO, 6, list('BCDEFGHIJ'), ['Conta', 'Tipo', 'Saldo inicial', 'Entradas', 'Saídas', 'Saldo atual', 'Grupo', 'Parte do total', 'Situação'],
          [24, 16, 15, 15, 15, 17, 12, 24, 22])
zebra(CO, 'BCD', CT0, CT1)
calc_cols(CO, 'EFGHIJ', CT0, CT1)
for r in range(CT0, CT1 + 1):
    CO[f'D{r}'].number_format = MOEDA
    CO[f'E{r}'] = (f'=IF(B{r}="",0,SUMIFS(lValor,lMeio,B{r},lTipo,"Receita",lConf,1)+SUMIFS(lValor,lDest,B{r},lTipo,"Transferência",lConf,1)'
                   f'+SUMIFS(lValor,lMeio,B{r},lTipo,"Ajuste de saldo",lConf,1))')
    CO[f'F{r}'] = (f'=IF(B{r}="",0,SUMIFS(lValor,lMeio,B{r},lTipo,"Despesa",lConf,1)+SUMIFS(lValor,lMeio,B{r},lTipo,"Transferência",lConf,1)'
                   f'+SUMIFS(lValor,lMeio,B{r},lTipo,"Pagamento de fatura",lConf,1))')
    CO[f'G{r}'] = f'=IF(B{r}="",0,D{r}+E{r}-F{r})'
    CO[f'H{r}'] = f'=IF(B{r}="","",IF(OR(C{r}="Poupança",C{r}="Investimento"),"Guardado","Dia a dia"))'
    CO[f'I{r}'] = f'=IF(OR(B{r}="",G{r}<=0,SUMIF($G${CT0}:$G${CT1},">0")=0),"",REPT("█",ROUND(G{r}/SUMIF($G${CT0}:$G${CT1},">0")*20,0))&" "&ROUND(G{r}/SUMIF($G${CT0}:$G${CT1},">0")*100,0)&"%")'
    CO[f'J{r}'] = f'=IF(B{r}="","",IF(G{r}<0,"✖ Saldo negativo",IF(H{r}="Guardado","● Reserva / investimento","✔ Ok")))'
    for col in 'EFG':
        CO[f'{col}{r}'].number_format = MOEDA
    CO[f'G{r}'].font = F(10, C['tinta'], True)
    CO[f'I{r}'].font = F(9, C['azul'])
dv(CO, '=lst_TipoConta', f'C{CT0}:C{CT1}', msg='Escolha o tipo da conta.')
CO.conditional_formatting.add(f'J{CT0}:J{CT1}', FormulaRule(formula=[f'LEFT(J{CT0},1)="✖"'], font=Font(color=C['vermelho'], bold=True), fill=fill(C['vermelhoF'])))
CO.conditional_formatting.add(f'J{CT0}:J{CT1}', FormulaRule(formula=[f'LEFT(J{CT0},1)="✔"'], font=Font(color=C['verde'], bold=True)))
CO.conditional_formatting.add(f'H{CT0}:H{CT1}', CellIsRule(operator='equal', formula=['"Guardado"'], font=Font(color=C['verde'], bold=True)))
# totais
r = CT1 + 2
put(CO, f'B{r}', 'Dia a dia (conta corrente e dinheiro)', 10, negrito=True)
put(CO, f'G{r}', '=SUMIF(cGrupo,"Dia a dia",cSaldo)', 11, negrito=True, fmt=MOEDA)
put(CO, f'B{r + 1}', 'Guardado (poupança e investimentos)', 10, negrito=True)
put(CO, f'G{r + 1}', '=SUMIF(cGrupo,"Guardado",cSaldo)', 11, C['verde'], True, fmt=MOEDA)
put(CO, f'B{r + 2}', 'TOTAL EM TODAS AS CONTAS', 11, C['branco'], True, C['tinta'])
for col in 'CDEF':
    CO[f'{col}{r + 2}'].fill = fill(C['tinta'])
put(CO, f'G{r + 2}', '=SUM(cSaldo)', 13, C['lima'], True, C['tinta'], MOEDA)
CO.freeze_panes = 'C7'

# ================================================================== Cartões
KC = W['Cartões']
topo(KC, 'Cartões', 'Cartões de crédito', 'Fatura de cada mês, limite usado e o melhor dia para comprar', 'cartao', COR_ABA['Cartões'], largura=1180)
links(KC, 4)
legenda(KC, 'B5', 'Preencha nome, limite e os dias de fechamento e vencimento. Cada compra cai sozinha na fatura certa (compras a partir do fechamento vão para a fatura seguinte).', 'M5')
cabecalho(KC, 6, list('BCDEFGHIJKLM'), ['Cartão', 'Limite', 'Fecha dia', 'Vence dia', 'Fatura do mês (painel)', 'Pago no mês (painel)', 'Em aberto até este mês',
                                        'Limite usado', 'Disponível', '% do limite', 'Uso do limite', 'Melhor dia p/ comprar'],
          [22, 14, 13, 13, 17, 17, 18, 15, 15, 10, 22, 14])
zebra(KC, 'BCDE', K0, K1)
calc_cols(KC, 'FGHIJKLM', K0, K1)
PARC_ATE = '((lFim<={m})*lNP+(lFim>{m})*(lIni<={m})*({m}-lIni+1))'
for r in range(K0, K1 + 1):
    pagos = f'SUMIFS(lValor,lDest,B{r},lTipo,"Pagamento de fatura",lConf,1)'
    KC[f'F{r}'] = f'=IF(B{r}="",0,SUMPRODUCT((lMeio=B{r})*(lTipo="Despesa")*(lIni<=MesSel)*(lFim>=MesSel)*lVP))'
    KC[f'G{r}'] = f'=IF(B{r}="",0,SUMPRODUCT((lDest=B{r})*(lTipo="Pagamento de fatura")*(lIni=MesSel)*lConf*lValor))'
    KC[f'H{r}'] = f'=IF(B{r}="",0,MAX(0,SUMPRODUCT((lMeio=B{r})*(lTipo="Despesa")*lVP*{PARC_ATE.format(m="MesAtual")})-{pagos}))'
    KC[f'I{r}'] = f'=IF(B{r}="",0,MAX(0,SUMIFS(lValor,lMeio,B{r},lTipo,"Despesa")-{pagos}))'
    KC[f'J{r}'] = f'=IF(B{r}="",0,C{r}-I{r})'
    KC[f'K{r}'] = f'=IF(OR(B{r}="",N(C{r})=0),0,I{r}/C{r})'
    KC[f'L{r}'] = f'=IF(B{r}="","",REPT("█",MIN(20,ROUND(K{r}*20,0)))&REPT("░",MAX(0,20-ROUND(K{r}*20,0))))'
    KC[f'M{r}'] = f'=IF(OR(B{r}="",D{r}=""),"","dia "&D{r})'
    for col in 'CFGHIJ':
        KC[f'{col}{r}'].number_format = MOEDA
    KC[f'K{r}'].number_format = PCT
    KC[f'L{r}'].font = F(8, C['roxo'])
    KC[f'M{r}'].alignment = Alignment(horizontal='center', vertical='center')
dv(KC, '1', f'D{K0}:E{K1}', tipo='whole', msg='Use um dia entre 1 e 31.', operator='between', formula2='31')
KC.conditional_formatting.add(f'K{K0}:K{K1}', CellIsRule(operator='greaterThanOrEqual', formula=['0.8'], font=Font(color=C['vermelho'], bold=True), fill=fill(C['vermelhoF'])))
KC.conditional_formatting.add(f'K{K0}:K{K1}', CellIsRule(operator='between', formula=['0.5', '0.7999'], font=Font(color=C['ambar'], bold=True)))
KC[f'M{K0 - 1}'].comment = Comment('Comprando no dia do fechamento (ou logo depois), a compra só vence na fatura do mês seguinte: é o prazo mais longo para pagar.', 'Minhas Finanças')
# próximas faturas (6 meses a partir do mês do painel)
r0 = K1 + 3
put(KC, f'B{r0}', 'PRÓXIMAS FATURAS (a partir do mês escolhido no Painel)', 11, C['roxo'], True)
KC.row_dimensions[r0 + 1].height = 26
put(KC, f'B{r0 + 1}', 'Cartão', 9, C['branco'], True, C['roxo'], h='center')
for j in range(6):
    col = chr(ord('C') + j)
    put(KC, f'{col}{r0 + 1}', f'=UPPER(INDEX(lst_MesCurto,MOD(MesSel+{j},12)+1))&"/"&RIGHT(INT((MesSel+{j})/12),2)', 9, C['branco'], True, C['roxo'], h='center')
put(KC, f'I{r0 + 1}', 'Total 6 meses', 9, C['branco'], True, C['roxo'], h='center')
for i in range(K1 - K0 + 1):
    r = r0 + 2 + i
    put(KC, f'B{r}', f'=IF(B{K0 + i}="","",B{K0 + i})', 10, negrito=True, borda=BORDA)
    for j in range(6):
        col = chr(ord('C') + j)
        put(KC, f'{col}{r}', f'=IF($B{r}="",0,SUMPRODUCT((lMeio=$B{r})*(lTipo="Despesa")*(lIni<=MesSel+{j})*(lFim>=MesSel+{j})*lVP))', fmt=MOEDA, borda=BORDA)
    put(KC, f'I{r}', f'=SUM(C{r}:H{r})', negrito=True, fmt=MOEDA, borda=BORDA)
rt = r0 + 2 + (K1 - K0 + 1)
put(KC, f'B{rt}', 'Total', 10, C['branco'], True, C['tinta'])
for j in range(7):
    col = chr(ord('C') + j)
    put(KC, f'{col}{rt}', f'=SUM({col}{r0 + 2}:{col}{rt - 1})', 10, C['lima'], True, C['tinta'], MOEDA)
KC.conditional_formatting.add(f'C{r0 + 2}:H{rt - 1}', DataBarRule(start_type='num', start_value=0, end_type='max', color='A78BFA', showValue=True))
KC.freeze_panes = 'C7'
# gráfico: limite usado x disponível
ch = BarChart()
ch.type, ch.grouping, ch.overlap = 'bar', 'stacked', 100
ch.title = 'Limite usado x disponível'
for col, cor in (('I', 'E0662F'), ('J', '36B37E')):
    s_ref = Reference(KC, min_col=ord(col) - 64, min_row=K0 - 1, max_row=K0 + 3)
    ch.add_data(s_ref, titles_from_data=True)
ch.set_categories(Reference(KC, min_col=2, min_row=K0, max_row=K0 + 3))
for s, cor in zip(ch.series, ('E0662F', '36B37E')):
    s.graphicalProperties.solidFill = cor
    s.graphicalProperties.line.solidFill = 'FFFFFF'
ch.gapWidth = 60
ch.height, ch.width = 7.5, 16
ch.legend.position = 'b'

# ================================================================== Lançamentos
LS = W['Lançamentos']
topo(LS, 'Lançamentos', 'Lançamentos', 'Tudo o que entra e sai: receitas, despesas, cartão, transferências e pagamentos de fatura', 'lista', COR_ABA['Lançamentos'])
links(LS, 4)
legenda(LS, 'B5', 'Preencha uma linha por lançamento (amarelo). Tipo, categoria, conta e situação têm lista. As colunas cinzas são automáticas. Compra parcelada no cartão: valor TOTAL + nº de parcelas.', 'O5')
cabecalho(LS, 6, list('BCDEFGHIJKL'), ['Data', 'Descrição', 'Tipo', 'Categoria', 'Conta ou cartão', 'Destino (transferência / fatura)', 'Parcelas',
                                       'Valor', 'Situação', 'Caixinha', 'Observação'],
          [12, 30, 17, 22, 20, 22, 9, 14, 12, 20, 24])
cabecalho(LS, 6, list('NO'), ['Mês que conta', 'Alerta'], [12, 13], fundo=C['suave'])
cabecalho(LS, 6, list('PQRSTUVWXYZ'), ['cartão?', 'mês ini', 'nº parc', 'valor/parc', 'mês fim', 'confirmado', 'grupo', 'origem', 'destino', 'previsão', 'ranking'],
          [7, 8, 7, 11, 8, 9, 13, 10, 10, 8, 10], fundo='CBD5E1', cor=C['tinta'])
LS.column_dimensions['M'].width = 2
zebra(LS, 'BCDEFGHIJKL', L0, L1)
calc_cols(LS, 'NOPQRSTUVWXYZ', L0, L1)
for r in range(L0, L1 + 1):
    LS[f'B{r}'].number_format = DATA
    LS[f'I{r}'].number_format = MOEDA
    LS[f'H{r}'].alignment = Alignment(horizontal='center', vertical='center')
    LS[f'N{r}'] = f'=IF(B{r}="","",DATE(INT(Q{r}/12),MOD(Q{r},12)+1,1))'
    LS[f'N{r}'].number_format = MESF
    LS[f'O{r}'] = f'=IF(OR(B{r}="",U{r}=1,P{r}=1,D{r}="Receita"),"",IF(B{r}<TODAY(),"Atrasado",IF(B{r}-TODAY()<=3,"Vence logo","")))'
    LS[f'P{r}'] = f'=IF(F{r}="",0,IF(COUNTIF(kNome,F{r})>0,1,0))'
    LS[f'Q{r}'] = (f'=IF(B{r}="",0,YEAR(B{r})*12+MONTH(B{r})-1+IF(P{r}=1,IF(DAY(B{r})>=INDEX(kFech,MATCH(F{r},kNome,0)),1,0)'
                   f'+IF(INDEX(kVenc,MATCH(F{r},kNome,0))<=INDEX(kFech,MATCH(F{r},kNome,0)),1,0),0))')
    LS[f'R{r}'] = f'=IF(P{r}=1,MAX(1,INT(N(H{r}))),1)'
    LS[f'S{r}'] = f'=IF(OR(B{r}="",N(I{r})=0),0,ROUND(I{r}/R{r},2))'
    LS[f'S{r}'].number_format = MOEDA
    LS[f'T{r}'] = f'=Q{r}+R{r}-1'
    LS[f'U{r}'] = f'=IF(OR(J{r}="A pagar",J{r}="A receber"),0,1)'
    LS[f'V{r}'] = f'=IF(E{r}="","",IFERROR(INDEX(gGrupo,MATCH(E{r},gNome,0)),""))'
    LS[f'W{r}'] = f'=IF(F{r}="","",IFERROR(INDEX(cGrupo,MATCH(F{r},cNome,0)),IF(P{r}=1,"Cartão","")))'
    LS[f'X{r}'] = f'=IF(G{r}="","",IFERROR(INDEX(cGrupo,MATCH(G{r},cNome,0)),IF(COUNTIF(kNome,G{r})>0,"Cartão","")))'
    LS[f'Y{r}'] = f'=IF(D{r}<>"Receita","",IFERROR(INDEX(gPrev,MATCH(E{r},gNome,0)),""))'
    LS[f'Z{r}'] = f'=IF(AND(D{r}="Despesa",Q{r}<=MesSel,T{r}>=MesSel,OR(FiltroConta="Todas as contas",F{r}=FiltroConta)),S{r}+ROW()/10000000,0)'
    for col in 'PQRSTUVWXYZ':
        LS[f'{col}{r}'].font = F(8, C['claro'])
# listas
dv(LS, '=lst_Tipos', f'D{L0}:D{L1}', msg='Escolha o tipo na lista.')
dv(LS, '=IF($D7="Receita",lst_CatRec,lst_CatDesp)', f'E{L0}:E{L1}')
dv(LS, '=lst_Meios', f'F{L0}:F{L1}', msg='Escolha uma conta ou cartão (cadastre em Contas / Cartões).')
dv(LS, '=IF($D7="Pagamento de fatura",lst_Cartoes,lst_Contas)', f'G{L0}:G{L1}')
dv(LS, '1', f'H{L0}:H{L1}', tipo='whole', msg='Parcelas: de 1 a 48.', operator='between', formula2='48')
dv(LS, '=IF($D7="Receita",lst_SitRec,lst_SitDesp)', f'J{L0}:J{L1}')
dv(LS, '=lst_Caixinhas', f'K{L0}:K{L1}')
dv(LS, '1/1/2000', f'B{L0}:B{L1}', tipo='date', msg='Digite uma data (dd/mm/aaaa).', operator='greaterThan')
# cores
LS.conditional_formatting.add(f'I{L0}:I{L1}', FormulaRule(formula=[f'$D{L0}="Receita"'], font=Font(color=C['verde'], bold=True)))
LS.conditional_formatting.add(f'I{L0}:I{L1}', FormulaRule(formula=[f'OR($D{L0}="Transferência",$D{L0}="Pagamento de fatura")'], font=Font(color=C['azul'])))
LS.conditional_formatting.add(f'D{L0}:D{L1}', FormulaRule(formula=[f'$D{L0}="Receita"'], font=Font(color=C['verde'], bold=True)))
LS.conditional_formatting.add(f'J{L0}:J{L1}', FormulaRule(formula=[f'OR($J{L0}="A pagar",$J{L0}="A receber")'], font=Font(color=C['ambar'], bold=True), fill=fill(C['ambarF'])))
LS.conditional_formatting.add(f'J{L0}:J{L1}', FormulaRule(formula=[f'OR($J{L0}="Pago",$J{L0}="Recebido")'], font=Font(color=C['verde'])))
LS.conditional_formatting.add(f'F{L0}:F{L1}', FormulaRule(formula=[f'$P{L0}=1'], font=Font(color=C['roxo'], bold=True)))
LS.conditional_formatting.add(f'O{L0}:O{L1}', CellIsRule(operator='equal', formula=['"Atrasado"'], font=Font(color=C['branco'], bold=True), fill=fill(C['vermelho'])))
LS.conditional_formatting.add(f'O{L0}:O{L1}', CellIsRule(operator='equal', formula=['"Vence logo"'], font=Font(color=C['ambar'], bold=True), fill=fill(C['ambarF'])))
LS.freeze_panes = 'D7'
LS.auto_filter.ref = f'B6:O{L1}'
LS.column_dimensions.group('P', 'Z', hidden=True, outline_level=1)

# ================================================================== Contas fixas
FX = W['Contas fixas']
topo(FX, 'Contas fixas', 'Contas fixas', 'O que se repete todo mês: aluguel, luz, internet, salário… e se já foi lançado este mês', 'repetir', COR_ABA['Contas fixas'], largura=1180)
links(FX, 4)
legenda(FX, 'B5', 'Cadastre aqui. Quando pagar/receber, lance em Lançamentos com a MESMA descrição: a situação muda sozinha para "✔ Lançada". O que falta entra na sobra prevista.', 'M5')
cabecalho(FX, 6, list('BCDEFGHIJKL'), ['Descrição', 'Tipo', 'Categoria', 'Conta ou cartão', 'Dia', 'Valor', 'Começa em', 'Termina em (opcional)',
                                       'Situação neste mês', 'Ainda não lançado', 'Próximo vencimento'],
          [28, 11, 22, 20, 7, 14, 13, 15, 18, 16, 16])
zebra(FX, 'BCDEFGHI', FX0, FX1)
calc_cols(FX, 'JKL', FX0, FX1)
for r in range(FX0, FX1 + 1):
    FX[f'G{r}'].number_format = MOEDA
    FX[f'H{r}'].number_format = DATA
    FX[f'I{r}'].number_format = DATA
    FX[f'F{r}'].alignment = Alignment(horizontal='center', vertical='center')
    FX[f'J{r}'] = (f'=IF(B{r}="","",IF(OR(AND(H{r}<>"",H{r}>FimMes),AND(I{r}<>"",I{r}<IniMesAtual)),"Fora do período",'
                   f'IF(COUNTIFS(lDesc,B{r},lData,">="&IniMesAtual,lData,"<="&FimMes)>0,"✔ Lançada",IF(DAY(TODAY())>N(F{r}),"⚠ Venceu: lance","Falta lançar"))))')
    FX[f'K{r}'] = f'=IF(OR(B{r}="",LEFT(J{r},1)="✔",J{r}="Fora do período",COUNTIF(kNome,E{r})>0),0,N(G{r}))'
    FX[f'K{r}'].number_format = MOEDA
    FX[f'L{r}'] = f'=IF(OR(B{r}="",N(F{r})=0),"",IF(LEFT(J{r},1)="✔",DATE(YEAR(TODAY()),MONTH(TODAY())+1,MIN(F{r},28)),DATE(YEAR(TODAY()),MONTH(TODAY()),MIN(F{r},DAY(FimMes)))))'
    FX[f'L{r}'].number_format = DATA
dv(FX, '=lst_TipoFixa', f'C{FX0}:C{FX1}')
dv(FX, '=IF($C7="Receita",lst_CatRec,lst_CatDesp)', f'D{FX0}:D{FX1}')
dv(FX, '=lst_Meios', f'E{FX0}:E{FX1}')
dv(FX, '1', f'F{FX0}:F{FX1}', tipo='whole', msg='Dia entre 1 e 31.', operator='between', formula2='31')
FX.conditional_formatting.add(f'J{FX0}:J{FX1}', FormulaRule(formula=[f'LEFT($J{FX0},1)="✔"'], font=Font(color=C['verde'], bold=True), fill=fill(C['verdeF'])))
FX.conditional_formatting.add(f'J{FX0}:J{FX1}', FormulaRule(formula=[f'LEFT($J{FX0},1)="⚠"'], font=Font(color=C['branco'], bold=True), fill=fill(C['vermelho'])))
FX.conditional_formatting.add(f'J{FX0}:J{FX1}', CellIsRule(operator='equal', formula=['"Falta lançar"'], font=Font(color=C['ambar'], bold=True), fill=fill(C['ambarF'])))
FX.conditional_formatting.add(f'C{FX0}:C{FX1}', CellIsRule(operator='equal', formula=['"Receita"'], font=Font(color=C['verde'], bold=True)))
r = FX1 + 2
put(FX, f'B{r}', 'Total de despesas fixas por mês', 10, negrito=True)
put(FX, f'G{r}', f'=SUMIFS(G{FX0}:G{FX1},C{FX0}:C{FX1},"Despesa")', 11, C['despesa'], True, fmt=MOEDA)
put(FX, f'B{r + 1}', 'Total de receitas fixas por mês', 10, negrito=True)
put(FX, f'G{r + 1}', f'=SUMIFS(G{FX0}:G{FX1},C{FX0}:C{FX1},"Receita")', 11, C['verde'], True, fmt=MOEDA)
put(FX, f'B{r + 2}', 'Ainda falta lançar neste mês', 10, negrito=True)
put(FX, f'G{r + 2}', f'=SUM(K{FX0}:K{FX1})', 11, C['ambar'], True, fmt=MOEDA)
FX.freeze_panes = 'C7'

# ================================================================== Previsão (autônomo)
PV = W['Previsão']
topo(PV, 'Previsão', 'Previsão de recebimentos', 'Para quem ganha por mês sem valor fixo: quanto prevê, quanto entrou e quanto falta', 'maleta', COR_ABA['Previsão'], largura=1180)
links(PV, 4)
legenda(PV, 'B5', 'Contam as receitas das categorias marcadas "Entra na previsão = Sim" (em Categorias). No fim do mês, feche: "recebi" ou "não recebi" (o que faltava deixa de contar).', 'L5')
PV.row_dimensions[7].height = 24
PV.row_dimensions[8].height = 24
put(PV, 'B7', 'Previsão padrão por mês', 10, negrito=True)
put(PV, 'C7', None, 12, C['tinta'], True, C['input'], MOEDA, borda=CAIXA)
put(PV, 'B8', 'Vale a partir de', 10, negrito=True)
put(PV, 'C8', None, 11, C['tinta'], True, C['input'], MESF, borda=CAIXA)
PV['C7'].comment = Comment('Este valor é usado em todos os meses a partir da data ao lado. Para um mês diferente, digite na coluna "Previsto (só este mês)".', 'Minhas Finanças')
# resumo à direita
caixas = [('F7', 'ESTE MÊS: FALTA RECEBER', f'=SUMIFS(G{P0}:G{P1},B{P0}:B{P1},IniMesAtual)', C['ambar'], MOEDA),
          ('H7', 'COSTUMA RECEBER', f'=IF(COUNTIFS(B{P0}:B{P1},"<"&IniMesAtual,B{P0}:B{P1},">="&EDATE(IniMesAtual,-6),D{P0}:D{P1},">0")<3,"—",'
                                 f'SUMIFS(E{P0}:E{P1},B{P0}:B{P1},"<"&IniMesAtual,B{P0}:B{P1},">="&EDATE(IniMesAtual,-6),D{P0}:D{P1},">0")/'
                                 f'SUMIFS(D{P0}:D{P1},B{P0}:B{P1},"<"&IniMesAtual,B{P0}:B{P1},">="&EDATE(IniMesAtual,-6),D{P0}:D{P1},">0"))', C['azul'], PCT),
          ('J7', 'VALOR SUGERIDO', f'=IF(H8="—","—",IF(ABS(H7-1)<=0.1,"Está acertando",FLOOR(SUMIFS(E{P0}:E{P1},B{P0}:B{P1},"<"&IniMesAtual,B{P0}:B{P1},">="&EDATE(IniMesAtual,-6),D{P0}:D{P1},">0")/'
                                f'COUNTIFS(B{P0}:B{P1},"<"&IniMesAtual,B{P0}:B{P1},">="&EDATE(IniMesAtual,-6),D{P0}:D{P1},">0"),50)))', '0D9488', MOEDA0)]
for ref, rot, f, cor, fmt in caixas:
    col = ref[0]
    col2 = chr(ord(col) + 1)
    put(PV, f'{col}6', rot, 8, C['suave'], True, C['fundo'])
    PV.merge_cells(f'{col}6:{col2}6')
    put(PV, f'{col}7', f, 16, cor, True, C['fundo'], fmt, h='left')
    PV.merge_cells(f'{col}7:{col2}7')
    PV[f'{col2}6'].fill = fill(C['fundo'])
    PV[f'{col2}7'].fill = fill(C['fundo'])
put(PV, 'H8', f'=IF(COUNTIFS(B{P0}:B{P1},"<"&IniMesAtual,B{P0}:B{P1},">="&EDATE(IniMesAtual,-6),D{P0}:D{P1},">0")<3,"—","do que prevê (últimos 6 meses)")', 8, C['suave'], fundo=C['fundo'])
PV.merge_cells('H8:I8')
put(PV, 'J8', '=IF(H8="—","precisa de 3 meses terminados","média recebida, arredondada")', 8, C['suave'], fundo=C['fundo'])
PV.merge_cells('J8:K8')
put(PV, 'F8', '=IF(F7>0,"já soma na sobra prevista","")', 8, C['suave'], fundo=C['fundo'])
PV.merge_cells('F8:G8')
cabecalho(PV, P0 - 1, list('BCDEFGHIJK'), ['Mês', 'Previsto (só este mês)', 'Previsto', 'Recebido', 'Lançado a receber', 'Falta receber', '% alcançado', 'Progresso',
                                            'Fechamento do mês', 'Situação'], [22, 16, 14, 14, 14, 14, 11, 22, 23, 32], alt=32)
zebra(PV, 'BCJ', P0, P1)
calc_cols(PV, 'DEFGHIK', P0, P1)
ini = date(2026, 1, 1)
for i in range(P1 - P0 + 1):
    r = P0 + i
    PV[f'B{r}'] = date(ini.year + (ini.month - 1 + i) // 12, (ini.month - 1 + i) % 12 + 1, 1)
    PV[f'B{r}'].number_format = MESF
    PV[f'B{r}'].fill = fill('F8FAFC')
    idx = f'(YEAR(B{r})*12+MONTH(B{r})-1)'
    PV[f'D{r}'] = f'=IF(C{r}<>"",N(C{r}),IF(AND(N($C$7)>0,$C$8<>"",B{r}>=$C$8),$C$7,0))'
    PV[f'E{r}'] = f'=SUMPRODUCT((lTipo="Receita")*(lPrev="Sim")*(lIni={idx})*lConf*lValor)'
    PV[f'F{r}'] = f'=SUMPRODUCT((lTipo="Receita")*(lPrev="Sim")*(lIni={idx})*(1-lConf)*lValor)'
    PV[f'G{r}'] = f'=IF(OR(D{r}=0,LEFT(J{r},7)="Fechado"),0,MAX(0,D{r}-E{r}-F{r}))'
    PV[f'H{r}'] = f'=IF(D{r}=0,"",MIN(1,(E{r}+F{r})/D{r}))'
    PV[f'I{r}'] = f'=IF(D{r}=0,"",REPT("█",ROUND(H{r}*16,0))&REPT("░",16-ROUND(H{r}*16,0)))'
    PV[f'K{r}'] = (f'=IF(D{r}=0,"",IF(J{r}="Fechado - não recebi","Fechado: o resto não veio",IF(J{r}="Fechado - recebi","✔ Fechado",'
                   f'IF(E{r}+F{r}>=D{r},"✔ Previsão alcançada",IF(B{r}<IniMesAtual,"⚠ O mês acabou: feche a previsão",'
                   f'IF(B{r}>IniMesAtual,"Futuro",IF(TODAY()>=FimMes,"⚠ Último dia: recebeu o resto?","Em andamento")))))))')
    for col in 'CDEFG':
        PV[f'{col}{r}'].number_format = MOEDA
    PV[f'H{r}'].number_format = PCT
    PV[f'I{r}'].font = F(8, '0D9488')
dv(PV, '=lst_Fecho', f'J{P0}:J{P1}')
PV.conditional_formatting.add(f'K{P0}:K{P1}', FormulaRule(formula=[f'LEFT($K{P0},1)="⚠"'], font=Font(color=C['branco'], bold=True), fill=fill(C['ambar'])))
PV.conditional_formatting.add(f'K{P0}:K{P1}', FormulaRule(formula=[f'LEFT($K{P0},1)="✔"'], font=Font(color=C['verde'], bold=True)))
PV.conditional_formatting.add(f'B{P0}:K{P1}', FormulaRule(formula=[f'$B{P0}=IniMesAtual'], fill=fill('CCFBF1')))
PV.freeze_panes = f'C{P0}'
# gráfico previsto x recebido (12 meses até o atual)
pc = BarChart()
pc.type, pc.grouping = 'col', 'clustered'
pc.title = 'Previsto x recebido (12 meses)'
pc.add_data(Reference(CL, min_col=12, min_row=10, max_row=22), titles_from_data=True)
pc.add_data(Reference(CL, min_col=13, min_row=10, max_row=22), titles_from_data=True)
pc.set_categories(Reference(CL, min_col=11, min_row=11, max_row=22))
for s, cor in zip(pc.series, ('8C78E8', '36B37E')):
    s.graphicalProperties.solidFill = cor
    s.graphicalProperties.line.solidFill = 'FFFFFF'
pc.gapWidth, pc.overlap = 60, -8
pc.height, pc.width = 8.5, 17
pc.legend.position = 'b'
pc.y_axis.numFmt = MOEDA0
pc.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill='E2E8F0'))
PV.add_chart(pc, 'M11')

# ================================================================== Orçamento
OR = W['Orçamento']
topo(OR, 'Orçamento', 'Orçamento do mês', 'Limite de cada categoria e a regra 50/30/20 (mês escolhido no Painel)', 'alvo', COR_ABA['Orçamento'], largura=1100)
links(OR, 4)
legenda(OR, 'B5', 'Os limites são definidos em Categorias. O mês é o escolhido no Painel. Necessidades até 50% da renda, desejos até 30% e pelo menos 20% guardado.', 'K5')
put(OR, 'B7', '="Mês: "&Painel!$E$6&" de "&Painel!$H$6', 12, C['despesa'], True)
cabecalho(OR, 8, list('BCDEFG'), ['Regra 50/30/20', 'Gasto', '% da renda', 'Meta', 'Ideal (R$)', 'Situação'], [26, 15, 12, 10, 15, 30])
for i, g in enumerate(['Necessidades', 'Desejos', 'Poupança']):
    r = 9 + i
    cr = 114 + i
    put(OR, f'B{r}', g, 10, negrito=True, borda=BORDA)
    put(OR, f'C{r}', f'={CA}!C{cr}', fmt=MOEDA, borda=BORDA)
    put(OR, f'D{r}', f'={CA}!D{cr}', negrito=True, fmt=PCT, borda=BORDA, h='center')
    put(OR, f'E{r}', f'={CA}!E{cr}', fmt=PCT, cor=C['suave'], borda=BORDA, h='center')
    put(OR, f'F{r}', f'={CA}!F{cr}', fmt=MOEDA, cor=C['suave'], borda=BORDA)
    if g == 'Poupança':
        f = f'=IF({CA}!$D$22=0,"Sem receita no mês",IF(D{r}>=E{r},"✔ Meta batida","⚠ Faltam R$ "&FIXED(F{r}-C{r},2)))'
    else:
        f = f'=IF({CA}!$D$22=0,"Sem receita no mês",IF(D{r}<=E{r},"✔ Dentro do ideal","✖ Passou R$ "&FIXED(C{r}-F{r},2)))'
    put(OR, f'G{r}', f, 10, negrito=True, borda=BORDA)
OR.conditional_formatting.add('G9:G11', FormulaRule(formula=['LEFT(G9,1)="✔"'], font=Font(color=C['verde'], bold=True)))
OR.conditional_formatting.add('G9:G11', FormulaRule(formula=['LEFT(G9,1)="✖"'], font=Font(color=C['vermelho'], bold=True)))
OR.conditional_formatting.add('G9:G11', FormulaRule(formula=['LEFT(G9,1)="⚠"'], font=Font(color=C['ambar'], bold=True)))
OR.conditional_formatting.add('D9:D11', DataBarRule(start_type='num', start_value=0, end_type='num', end_value=1, color='F59E0B', showValue=True))
O0, O1 = 15, 54
cabecalho(OR, O0 - 1, list('BCDEFGHIJ'), ['Categoria', 'Grupo', 'Limite', 'Gasto no mês', 'Ainda cabe', '% usado', 'Uso', 'Situação', 'Média 3 meses antes'],
          [26, 15, 12, 15, 15, 10, 30, 22, 17])
calc_cols(OR, 'BCDEFGHIJ', O0, O1)
for i in range(O1 - O0 + 1):
    r = O0 + i
    k = i + 1
    OR[f'B{r}'] = f'=IFERROR(INDEX(gNome,MATCH({k},gNumDesp,0)),"")'
    OR[f'C{r}'] = f'=IF(B{r}="","",INDEX(gGrupo,MATCH(B{r},gNome,0)))'
    OR[f'D{r}'] = f'=IF(B{r}="","",INDEX(gLimite,MATCH(B{r},gNome,0)))'
    OR[f'E{r}'] = f'=IF(B{r}="",0,SUMPRODUCT((lTipo="Despesa")*(lCat=B{r})*(lIni<=MesSel)*(lFim>=MesSel)*lVP))'
    OR[f'F{r}'] = f'=IF(N(D{r})=0,"",D{r}-E{r})'
    OR[f'G{r}'] = f'=IF(N(D{r})=0,"",E{r}/D{r})'
    OR[f'H{r}'] = f'=IF(N(D{r})=0,"",REPT("█",MIN(20,ROUND(G{r}*20,0)))&REPT("░",MAX(0,20-ROUND(G{r}*20,0))))'
    OR[f'I{r}'] = f'=IF(B{r}="","",IF(N(D{r})=0,IF(E{r}>0,"sem limite",""),IF(G{r}>1,"✖ Estourou",IF(G{r}>=0.8,"⚠ Perto do limite","✔ Dentro"))))'
    media = '+'.join(f'SUMPRODUCT((lTipo="Despesa")*(lCat=B{r})*(lIni<=MesSel-{j})*(lFim>=MesSel-{j})*lVP)' for j in (1, 2, 3))
    OR[f'J{r}'] = f'=IF(B{r}="","",({media})/3)'
    for col in 'DEFJ':
        OR[f'{col}{r}'].number_format = MOEDA
    OR[f'G{r}'].number_format = PCT
    OR[f'H{r}'].font = F(8, C['despesa'])
OR.conditional_formatting.add(f'I{O0}:I{O1}', FormulaRule(formula=[f'LEFT(I{O0},1)="✖"'], font=Font(color=C['branco'], bold=True), fill=fill(C['vermelho'])))
OR.conditional_formatting.add(f'I{O0}:I{O1}', FormulaRule(formula=[f'LEFT(I{O0},1)="⚠"'], font=Font(color=C['ambar'], bold=True), fill=fill(C['ambarF'])))
OR.conditional_formatting.add(f'I{O0}:I{O1}', FormulaRule(formula=[f'LEFT(I{O0},1)="✔"'], font=Font(color=C['verde'], bold=True)))
OR.conditional_formatting.add(f'H{O0}:H{O1}', FormulaRule(formula=[f'N($G{O0})>1'], font=Font(color=C['vermelho'])))
OR.conditional_formatting.add(f'F{O0}:F{O1}', CellIsRule(operator='lessThan', formula=['0'], font=Font(color=C['vermelho'], bold=True)))
OR.freeze_panes = f'C{O0}'

# ================================================================== Caixinhas
CX = W['Caixinhas']
topo(CX, 'Caixinhas', 'Caixinhas', 'Dinheiro separado para cada objetivo: reserva de emergência, viagem, IPVA…', 'cofrinho', COR_ABA['Caixinhas'], largura=1180)
links(CX, 4)
legenda(CX, 'B5', 'Crie a caixinha aqui. Para guardar, lance uma Transferência da conta do dia a dia para a poupança/investimento e escolha a caixinha. Para resgatar, o caminho de volta.', 'P5')
cabecalho(CX, 6, list('BCDEFGHIJKLMNOP'), ['Caixinha', 'Tipo', 'Meta', 'Até quando', 'Já tinha guardado', 'Guardado na planilha', 'Total guardado', 'Falta',
                                           'Meses até a meta', 'Guardar por mês', 'Guardado este mês', 'Falta este mês', '% da meta', 'Progresso', 'Situação'],
          [24, 22, 13, 12, 14, 14, 14, 13, 10, 13, 13, 13, 9, 20, 34])
zebra(CX, 'BCDEF', X0, X1)
calc_cols(CX, 'GHIJKLMNOP', X0, X1)
MOV = '((lGD="Guardado")*(lGO<>"Guardado")-(lGO="Guardado")*(lGD<>"Guardado"))'
for r in range(X0, X1 + 1):
    CX[f'E{r}'].number_format = MESF
    CX[f'G{r}'] = f'=IF(B{r}="",0,SUMPRODUCT((lCx=B{r})*(lTipo="Transferência")*lConf*lValor*{MOV}))'
    CX[f'H{r}'] = f'=IF(B{r}="",0,N(F{r})+G{r})'
    CX[f'I{r}'] = f'=IF(B{r}="",0,MAX(0,N(D{r})-H{r}))'
    CX[f'J{r}'] = f'=IF(OR(B{r}="",E{r}=""),"",MAX(1,YEAR(E{r})*12+MONTH(E{r})-1-MesAtual))'
    CX[f'L{r}'] = f'=IF(B{r}="",0,SUMPRODUCT((lCx=B{r})*(lTipo="Transferência")*(lIni=MesAtual)*lConf*lValor*{MOV}))'
    CX[f'K{r}'] = f'=IF(OR(B{r}="",J{r}=""),0,ROUNDUP((I{r}+MAX(0,L{r}))/J{r},2))'
    CX[f'M{r}'] = f'=IF(B{r}="",0,MAX(0,K{r}-L{r}))'
    CX[f'N{r}'] = f'=IF(N(D{r})=0,"",MIN(1,H{r}/D{r}))'
    CX[f'O{r}'] = f'=IF(N(D{r})=0,"",REPT("█",ROUND(N{r}*16,0))&REPT("░",16-ROUND(N{r}*16,0)))'
    CX[f'P{r}'] = (f'=IF(B{r}="","",IF(H{r}>=N(D{r}),"★ Meta alcançada!",IF(J{r}="","Defina a data da meta",'
                   f'IF(M{r}<=0.005,"✔ Mês em dia","Falta guardar R$ "&FIXED(M{r},2)&" este mês"))))')
    for col in 'DFGHIKLM':
        CX[f'{col}{r}'].number_format = MOEDA
    CX[f'N{r}'].number_format = PCT
    CX[f'O{r}'].font = F(8, C['verde'])
    CX[f'J{r}'].alignment = Alignment(horizontal='center', vertical='center')
dv(CX, '=lst_TipoCx', f'C{X0}:C{X1}')
CX.conditional_formatting.add(f'P{X0}:P{X1}', FormulaRule(formula=[f'LEFT(P{X0},1)="★"'], font=Font(color=C['branco'], bold=True), fill=fill(C['verde'])))
CX.conditional_formatting.add(f'P{X0}:P{X1}', FormulaRule(formula=[f'LEFT(P{X0},1)="✔"'], font=Font(color=C['verde'], bold=True)))
CX.conditional_formatting.add(f'P{X0}:P{X1}', FormulaRule(formula=[f'LEFT(P{X0},5)="Falta"'], font=Font(color=C['ambar'], bold=True), fill=fill(C['ambarF'])))
r = X1 + 2
put(CX, f'B{r}', 'Total guardado nas caixinhas', 10, negrito=True)
put(CX, f'H{r}', f'=SUM(H{X0}:H{X1})', 12, C['verde'], True, fmt=MOEDA)
put(CX, f'B{r + 1}', 'Guardar por mês (todas)', 10, negrito=True)
put(CX, f'K{r + 1}', f'=SUM(K{X0}:K{X1})', 12, C['tinta'], True, fmt=MOEDA)
CX.freeze_panes = 'C7'

# ================================================================== Dívidas
DV = W['Dívidas']
topo(DV, 'Dívidas', 'Sair das dívidas', 'Quanto deve, quando termina de pagar e qual dívida atacar primeiro', 'corrente', COR_ABA['Dívidas'], largura=1180)
links(DV, 4)
legenda(DV, 'B5', 'Preencha o saldo que deve hoje, os juros ao mês e quanto paga por mês. A planilha calcula prazo, juros e a ordem: primeiro a de maior juros (método avalanche).', 'L5')
cabecalho(DV, 6, list('BCDEFGHIJKL'), ['Dívida', 'Credor', 'Saldo devedor', 'Juros ao mês', 'Paga por mês', 'Meses p/ quitar', 'Termina em',
                                       'Ainda vai pagar', 'Juros que vai pagar', 'Ordem', 'Situação'],
          [24, 18, 15, 11, 14, 12, 12, 15, 15, 8, 34])
zebra(DV, 'BCDEF', D0, D1)
calc_cols(DV, 'GHIJKL', D0, D1)
for r in range(D0, D1 + 1):
    DV[f'D{r}'].number_format = MOEDA
    DV[f'E{r}'].number_format = '0.00%'
    DV[f'F{r}'].number_format = MOEDA
    DV[f'G{r}'] = f'=IF(OR(B{r}="",N(D{r})<=0),"",IF(N(F{r})<=N(D{r})*N(E{r}),"Não quita",ROUNDUP(NPER(N(E{r}),-F{r},D{r}),0)))'
    DV[f'H{r}'] = f'=IF(ISNUMBER(G{r}),EDATE(IniMesAtual,G{r}-1),"")'
    DV[f'I{r}'] = f'=IF(ISNUMBER(G{r}),F{r}*NPER(N(E{r}),-F{r},D{r}),"")'
    DV[f'J{r}'] = f'=IF(ISNUMBER(G{r}),I{r}-D{r},"")'
    DV[f'K{r}'] = f'=IF(OR(B{r}="",N(D{r})<=0),"",SUMPRODUCT(($D${D0}:$D${D1}>0)*(($E${D0}:$E${D1}>N(E{r}))+($E${D0}:$E${D1}=N(E{r}))*(ROW($E${D0}:$E${D1})<ROW(E{r}))))+1)'
    DV[f'L{r}'] = (f'=IF(B{r}="","",IF(N(D{r})<=0,"★ Quitada!",IF(G{r}="Não quita","✖ O pagamento não cobre os juros: aumente",'
                   f'IF(K{r}=1,"➜ Ataque esta primeiro (maior juros)","Pague o mínimo e espere a vez"))))')
    DV[f'H{r}'].number_format = MESF
    for col in 'IJ':
        DV[f'{col}{r}'].number_format = MOEDA
    for col in 'GK':
        DV[f'{col}{r}'].alignment = Alignment(horizontal='center', vertical='center')
DV.conditional_formatting.add(f'L{D0}:L{D1}', FormulaRule(formula=[f'LEFT(L{D0},1)="✖"'], font=Font(color=C['branco'], bold=True), fill=fill(C['vermelho'])))
DV.conditional_formatting.add(f'L{D0}:L{D1}', FormulaRule(formula=[f'LEFT(L{D0},1)="➜"'], font=Font(color=C['vermelho'], bold=True), fill=fill(C['vermelhoF'])))
DV.conditional_formatting.add(f'L{D0}:L{D1}', FormulaRule(formula=[f'LEFT(L{D0},1)="★"'], font=Font(color=C['verde'], bold=True)))
DV.conditional_formatting.add(f'D{D0}:D{D1}', DataBarRule(start_type='num', start_value=0, end_type='max', color='F87171', showValue=True))
r = D1 + 2
for i, (t, f, fmt, cor) in enumerate([
        ('Total que deve hoje', f'=SUM(D{D0}:D{D1})', MOEDA, C['vermelho']),
        ('Paga por mês (todas)', f'=SUMIF(D{D0}:D{D1},">0",F{D0}:F{D1})', MOEDA, C['tinta']),
        ('Juros que ainda vai pagar', f'=SUM(J{D0}:J{D1})', MOEDA, C['ambar']),
        ('Livre das dívidas em', f'=IF(COUNTIF(G{D0}:G{D1},"Não quita")>0,"Aumente o pagamento",IF(COUNT(H{D0}:H{D1})=0,"—",MAX(H{D0}:H{D1})))', MESF, C['verde'])]):
    put(DV, f'B{r + i}', t, 10, negrito=True)
    put(DV, f'D{r + i}', f, 12, cor, True, fmt=fmt, h='left')
DV.freeze_panes = 'C7'
dc = BarChart()
dc.type = 'bar'
dc.title = 'Saldo de cada dívida'
dc.add_data(Reference(DV, min_col=4, min_row=D0 - 1, max_row=D0 + 5), titles_from_data=True)
dc.set_categories(Reference(DV, min_col=2, min_row=D0, max_row=D0 + 5))
dc.series[0].graphicalProperties.solidFill = 'F87171'
dc.series[0].graphicalProperties.line.solidFill = 'FFFFFF'
dc.legend = None
dc.height, dc.width = 7, 15
dc.x_axis.numFmt = MOEDA0

# ================================================================== Resumo do ano
RA = W['Resumo do ano']
topo(RA, 'Resumo do ano', 'Resumo do ano', 'Mês a mês: o que entrou, o que saiu, quanto sobrou e quanto foi guardado', 'grafico', COR_ABA['Resumo do ano'], largura=1100)
links(RA, 4)
put(RA, 'B6', 'Ano:', 11, negrito=True, h='right')
put(RA, 'C6', 2026, 13, C['tinta'], True, C['input'], '0', h='center', borda=CAIXA)
dv(RA, '=lst_Anos', 'C6')
put(RA, 'D6', '◀ escolha o ano', 9, C['suave'], it=True)
cabecalho(RA, 8, list('BCDEFGHI'), ['Mês', 'Entradas', 'Saídas', 'Resultado', 'Guardado', '% que sobrou', 'Acumulado no ano', 'Resultado'], [14, 15, 15, 15, 15, 12, 17, 26])
for i in range(12):
    r = 9 + i
    m = f'($C$6*12+{i})'
    put(RA, f'B{r}', f'=INDEX(lst_Meses,{i + 1})', 10, negrito=True, borda=BORDA)
    put(RA, f'C{r}', f'=SUMPRODUCT((lTipo="Receita")*(lIni={m})*lVP)', cor=C['verde'], fmt=MOEDA, borda=BORDA)
    put(RA, f'D{r}', f'=SUMPRODUCT((lTipo="Despesa")*(lIni<={m})*(lFim>={m})*lVP)', cor=C['despesa'], fmt=MOEDA, borda=BORDA)
    put(RA, f'E{r}', f'=C{r}-D{r}', negrito=True, fmt=MOEDA, borda=BORDA)
    put(RA, f'F{r}', f'=SUMPRODUCT((lTipo="Transferência")*(lIni={m})*lConf*lValor*{MOV})', fmt=MOEDA, borda=BORDA)
    put(RA, f'G{r}', f'=IF(C{r}>0,E{r}/C{r},"")', fmt=PCT, borda=BORDA, h='center')
    put(RA, f'H{r}', f'=SUM($E$9:E{r})', fmt=MOEDA, borda=BORDA)
    put(RA, f'I{r}', f'=IF(AND(C{r}=0,D{r}=0),"",IF(E{r}>=0,"▲ sobrou","▼ faltou"))', borda=BORDA)
put(RA, 'B21', 'TOTAL', 10, C['branco'], True, C['tinta'])
for col in 'CDEF':
    put(RA, f'{col}21', f'=SUM({col}9:{col}20)', 11, C['lima'], True, C['tinta'], MOEDA)
put(RA, 'G21', '=IF(C21>0,E21/C21,"")', 11, C['lima'], True, C['tinta'], PCT, h='center')
RA['H21'].fill = fill(C['tinta'])
RA['I21'].fill = fill(C['tinta'])
for i, (t, f, fmt) in enumerate([
        ('Média de entradas por mês', '=IF(COUNTIF(C9:C20,">0")=0,0,C21/COUNTIF(C9:C20,">0"))', MOEDA),
        ('Média de saídas por mês', '=IF(COUNTIF(D9:D20,">0")=0,0,D21/COUNTIF(D9:D20,">0"))', MOEDA),
        ('Melhor mês', '=IF(COUNT(G9:G20)=0,"—",INDEX(B9:B20,MATCH(MAX(E9:E20),E9:E20,0)))', None),
        ('Mês mais apertado', '=IF(COUNT(G9:G20)=0,"—",INDEX(B9:B20,MATCH(MIN(E9:E20),E9:E20,0)))', None)]):
    put(RA, f'B{23 + i}', t, 10, negrito=True)
    put(RA, f'D{23 + i}', f, 11, C['tinta'], True, fmt=fmt, h='left')
RA.conditional_formatting.add('E9:E20', CellIsRule(operator='lessThan', formula=['0'], font=Font(color=C['vermelho'], bold=True)))
RA.conditional_formatting.add('I9:I20', FormulaRule(formula=['LEFT(I9,1)="▼"'], font=Font(color=C['vermelho'], bold=True)))
RA.conditional_formatting.add('I9:I20', FormulaRule(formula=['LEFT(I9,1)="▲"'], font=Font(color=C['verde'], bold=True)))
RA.conditional_formatting.add('G9:G20', DataBarRule(start_type='num', start_value=0, end_type='num', end_value=0.5, color='818CF8', showValue=True))
rc = BarChart()
rc.type, rc.grouping = 'col', 'clustered'
rc.title = 'Entradas x saídas no ano'
rc.add_data(Reference(RA, min_col=3, min_row=8, max_row=20), titles_from_data=True)
rc.add_data(Reference(RA, min_col=4, min_row=8, max_row=20), titles_from_data=True)
rc.set_categories(Reference(RA, min_col=2, min_row=9, max_row=20))
for s, cor in zip(rc.series, ('36B37E', 'E0662F')):
    s.graphicalProperties.solidFill = cor
    s.graphicalProperties.line.solidFill = 'FFFFFF'
lc = LineChart()
lc.add_data(Reference(RA, min_col=8, min_row=8, max_row=20), titles_from_data=True)
lc.series[0].graphicalProperties.line.solidFill = '6366F1'
lc.series[0].graphicalProperties.line.width = 28000
lc.series[0].smooth = True
rc += lc
rc.gapWidth, rc.overlap = 50, -8
rc.height, rc.width = 9, 20
rc.legend.position = 'b'
rc.y_axis.numFmt = MOEDA0
rc.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill='E2E8F0'))
RA.add_chart(rc, 'K8')

# ================================================================== Painel
PN = W['Painel']
larg = {'A': 1.5, 'B': 24, 'C': 2.5}
CARD = ['DEFG', 'IJKL', 'NOPQ', 'STUV']
for col in 'DEFGHIJKLMNOPQRSTUV':
    larg[col] = 7.0
larg['W'] = 2
for col, w in larg.items():
    PN.column_dimensions[col].width = w
area(PN, 'A1:W80', C['fundo'])
IMG.hero(f'{DIR}/hero.png', 1240, 150)
im = XLImage(f'{DIR}/hero.png')
im.width, im.height = 1240, 150
PN.add_image(im, 'A1')
for r in range(1, 5):
    PN.row_dimensions[r].height = 150 * .75 / 4
PN.row_dimensions[5].height = 10
# menu lateral
area(PN, 'A1:W103', C['fundo'])
area(PN, 'B6:B102', C['menu'])
put(PN, 'B6', 'MENU', 8, '64748B', True, C['menu'], h='center')
menu = [('⌂  Início', 'Início'), ('▣  Painel', 'Painel'), ('?  Como usar', 'Como usar'), ('≡  Lançamentos', 'Lançamentos'), ('◫  Contas', 'Contas'), ('▭  Cartões', 'Cartões'),
        ('↻  Contas fixas', 'Contas fixas'), ('◷  Previsão (autônomo)', 'Previsão'), ('◎  Orçamento 50/30/20', 'Orçamento'), ('◍  Caixinhas', 'Caixinhas'),
        ('⛓  Dívidas', 'Dívidas'), ('▤  Resumo do ano', 'Resumo do ano'), ('◆  Categorias', 'Categorias')]
for i, (txt, aba) in enumerate(menu):
    r = 7 + i
    PN.row_dimensions[r].height = 24
    atual = aba == 'Painel'
    put(PN, f'B{r}', f'=HYPERLINK("#{q(aba)}!A1","{txt}")', 10, C['menu'] if atual else 'CBD5E1', atual, C['lima'] if atual else C['menu'])
put(PN, 'B21', '+ NOVO LANÇAMENTO', 9, C['menu'], True, C['lima'], h='center')
PN['B21'].value = f'=HYPERLINK("#{LA}!B"&MIN({L1},COUNTA(lData)+{L0}),"+  NOVO LANÇAMENTO")'
PN.row_dimensions[21].height = 28
put(PN, 'B23', '="Hoje: "&RIGHT("0"&DAY(TODAY()),2)&"/"&RIGHT("0"&MONTH(TODAY()),2)&"/"&YEAR(TODAY())', 9, '94A3B8', fundo=C['menu'], h='center')
put(PN, 'B24', 'Minhas Finanças · planilha', 8, '475569', fundo=C['menu'], h='center')
# seletores
PN.row_dimensions[6].height = 30
put(PN, 'D6', 'Mês:', 10, C['tinta'], True, C['fundo'], h='right')
put(PN, 'E6', 'Dezembro', 12, '0F766E', True, C['branco'], h='center', borda=CAIXA)
PN.merge_cells('E6:F6')
put(PN, 'G6', 'Ano', 9, C['suave'], fundo=C['fundo'], h='right')
put(PN, 'H6', 2026, 12, '0F766E', True, C['branco'], '0', h='center', borda=CAIXA)
PN.merge_cells('H6:I6')
put(PN, 'J6', 'Conta:', 10, C['tinta'], True, C['fundo'], h='right')
put(PN, 'K6', 'Todas as contas', 11, '0F766E', True, C['branco'], h='center', borda=CAIXA)
PN.merge_cells('K6:N6')
put(PN, 'O6', '◀ mude aqui', 9, C['suave'], it=True, fundo=C['fundo'])
put(PN, 'S6', 'LICENCIADO PARA', 7, C['suave'], True, C['fundo'], h='right')
put(PN, 'T6', 'Seu nome aqui' if not EXEMPLO else 'Ana Souza (exemplo)', 10, C['tinta'], True, C['branco'], h='center', borda=CAIXA)
PN.merge_cells('T6:V6')
dv(PN, '=lst_Meses', 'E6')
dv(PN, '=lst_Anos', 'H6')
dv(PN, '=lst_Filtro', 'K6')
put(PN, 'D8', '="Visão de "&LOWER(Painel!$E$6)&" de "&Painel!$H$6&IF(FiltroConta="Todas as contas",""," · só "&FiltroConta)', 14, C['tinta'], True, C['fundo'])
PN.row_dimensions[8].height = 26
MSG = (f'=IF({CA}!$D$22+{CA}!$E$22=0,"➜ Comece lançando suas receitas e despesas na aba Lançamentos",'
       f'IF({CA}!$F$22<0,"⚠ Neste mês saiu R$ "&FIXED(-{CA}!$F$22,2)&" a mais do que entrou",'
       f'IF({CA}!$B$29>=0.2,"★ Parabéns! Sobrou "&FIXED({CA}!$B$29*100,0)&"% do que entrou (meta: 20%)",'
       f'"➜ Sobrou "&FIXED({CA}!$B$29*100,0)&"% do que entrou · faltam R$ "&FIXED({CA}!$D$22*0.2-{CA}!$F$22,2)&" para a meta de 20%")))')
put(PN, 'N8', MSG, 10, C['tinta'], True, 'ECFCCB', h='center')
PN.merge_cells('N8:V8')
PN.conditional_formatting.add('N8', FormulaRule(formula=['LEFT(N8,1)="⚠"'], font=Font(color='FFFFFF', bold=True), fill=fill(C['vermelho'])))
PN.conditional_formatting.add('N8', FormulaRule(formula=['LEFT(N8,1)="★"'], font=Font(color='FFFFFF', bold=True), fill=fill(C['verde'])))

def imagem(ws, caminho, col, linha, w, h, dx=0, dy=0):
    im = XLImage(caminho)
    im.width, im.height = w, h
    m = AnchorMarker(col=column_index_from_string(col) - 1, colOff=pixels_to_EMU(dx), row=linha - 1, rowOff=pixels_to_EMU(dy))
    im.anchor = OneCellAnchor(_from=m, ext=XDRPositiveSize2D(pixels_to_EMU(w), pixels_to_EMU(h)))
    ws.add_image(im)

def kpi(linha, grupo, simbolo, cor, rotulo, valor, sub, fmt=MOEDA, tam=19, alerta=None):
    a, b, c_, d = grupo
    r1, r2, r3 = linha, linha + 1, linha + 2
    PN.row_dimensions[r1].height = 27
    PN.row_dimensions[r2].height = 32
    PN.row_dimensions[r3].height = 30
    area(PN, f'{a}{r1}:{d}{r3}', C['branco'])
    caminho = f'{DIR}/kpi_{simbolo}.png'
    IMG.icone_kpi(caminho, simbolo, '#' + cor, 64)
    imagem(PN, caminho, a, r1, 30, 30, 10, 5)
    put(PN, f'{b}{r1}', rotulo, 8, C['suave'], True, C['branco'], h='left')
    PN.merge_cells(f'{b}{r1}:{d}{r1}')
    put(PN, f'{a}{r2}', valor, tam, cor, True, C['branco'], fmt, h='left')
    PN.merge_cells(f'{a}{r2}:{d}{r2}')
    put(PN, f'{a}{r3}', sub, 8, C['suave'], fundo=C['branco'], h='left', v='top', quebra=True)
    PN.merge_cells(f'{a}{r3}:{d}{r3}')
    grosso = Side(style='thick', color=cor)
    for r in (r1, r2, r3):
        PN[f'{a}{r}'].border = Border(left=grosso)
    if alerta:
        PN.conditional_formatting.add(f'{a}{r2}', FormulaRule(formula=[alerta], font=Font(color=C['vermelho'], bold=True)))

CAL = CA + '!'
kpi(9, CARD[0], 'sobe', C['verde'], 'ENTRADAS DO MÊS', f'={CAL}D22',
    f'=IF({CAL}D22=0,"Nada lançado","Recebido "&FIXED({CAL}B25,2)&IF({CAL}B26>0," · a receber "&FIXED({CAL}B26,2),""))')
kpi(9, CARD[1], 'desce', C['despesa'], 'SAÍDAS DO MÊS', f'={CAL}E22',
    f'=IF({CAL}E22=0,"Nada lançado",IF({CAL}E21>0,IF({CAL}B30>=0,"▲ ","▼ ")&FIXED(ABS({CAL}B30)*100,0)&"% vs. mês anterior · ","")&"cartão "&FIXED({CAL}B27,2))')
kpi(9, CARD[2], 'balanca', C['azul'], 'RESULTADO DO MÊS', f'={CAL}F22',
    f'=IF({CAL}D22=0,"",IF({CAL}F22>=0,"Sobrou "&FIXED({CAL}B29*100,0)&"% do que entrou","Saiu mais do que entrou"))', alerta=f'{CAL}F22<0')
kpi(9, CARD[3], 'cofrinho', C['verde'], 'GUARDADO NO MÊS', f'={CAL}G22',
    f'=IF({CAL}D22>0,FIXED(MAX(0,{CAL}G22)/{CAL}D22*100,0)&"% da renda · meta: 20%","Transferências para poupança/investimento")')
PN.row_dimensions[12].height = 10
kpi(13, CARD[0], 'banco', C['tinta'], 'SALDO EM TODAS AS CONTAS', f'={CAL}B43',
    f'="Dia a dia "&FIXED({CAL}B33,2)&" · guardado "&FIXED({CAL}B42,2)', alerta=f'{CAL}B43<0')
kpi(13, CARD[1], 'estrela', C['limaEsc'], 'SOBRA PREVISTA DO MÊS', f'={CAL}B40',
    f'="Saldo + a receber − contas e faturas"&IF({CAL}B39>0," · inclui "&FIXED({CAL}B39,2)&" da previsão","")', alerta=f'{CAL}B40<0')
kpi(13, CARD[2], 'relogio', '0D9488', 'PODE GASTAR POR DIA', f'={CAL}B41',
    f'="Até "&DAY(FimMes)&"/"&RIGHT("0"&MONTH(FimMes),2)&" · "&DiasRest&IF(DiasRest=1," dia"," dias")')
kpi(13, CARD[3], 'cartao', C['roxo'], 'FATURAS A PAGAR', f'={CAL}B36+{CAL}B44',
    f'=IF(COUNTIF(kPct,">=0.8")>0,"⚠ "&COUNTIF(kPct,">=0.8")&" cartão(ões) acima de 80% do limite · ","")&IF({CAL}B36>0,"Vencidas/este mês "&FIXED({CAL}B36,2)&" · ","")&"Próximo mês "&FIXED({CAL}B44,2)')
PN.row_dimensions[16].height = 12

def titulo_secao(ref, texto, ate):
    put(PN, ref, texto, 11, C['tinta'], True, C['branco'])
    PN.merge_cells(f'{ref}:{ate}')
    PN.row_dimensions[int(''.join(ch for ch in ref if ch.isdigit()))].height = 24

titulo_secao('D17', '  Entradas x saídas · 12 meses', 'L17')
titulo_secao('N17', '  Para onde foi o dinheiro', 'V17')
area(PN, 'D18:L33', C['branco'])
area(PN, 'N18:V33', C['branco'])
for r in range(18, 34):
    PN.row_dimensions[r].height = 18
bc = BarChart()
bc.type, bc.grouping = 'col', 'clustered'
bc.add_data(Reference(CL, min_col=4, min_row=10, max_row=22), titles_from_data=True)
bc.add_data(Reference(CL, min_col=5, min_row=10, max_row=22), titles_from_data=True)
bc.set_categories(Reference(CL, min_col=3, min_row=11, max_row=22))
for s, cor in zip(bc.series, ('36B37E', 'E0662F')):
    s.graphicalProperties.solidFill = cor
    s.graphicalProperties.line.solidFill = 'FFFFFF'
bc.gapWidth, bc.overlap = 55, -6
bc.legend.position = 't'
bc.y_axis.numFmt = MOEDA0
bc.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill='EEF2F7'))
bc.height, bc.width = 10.1, 12.8
PN.add_chart(bc, 'D18')
dn = DoughnutChart()
dn.add_data(Reference(CL, min_col=5, min_row=102, max_row=110), titles_from_data=False)
dn.set_categories(Reference(CL, min_col=4, min_row=102, max_row=110))
PALETA = ['8C78E8', '36B37E', 'E0662F', '3B82F6', 'F59E0B', 'EC4899', '14B8A6', '84CC16', 'A3A3B5']
for i, cor in enumerate(PALETA):
    pt = DataPoint(idx=i)
    pt.graphicalProperties.solidFill = cor
    pt.graphicalProperties.line.solidFill = 'FFFFFF'
    dn.series[0].dPt.append(pt)
dn.holeSize = 58
dn.legend.position = 'r'
dn.dataLabels = DataLabelList()
dn.dataLabels.showPercent = True
dn.dataLabels.showVal = False
dn.dataLabels.showCatName = False
dn.dataLabels.showSerName = False
dn.dataLabels.showLeaderLines = False
dn.dataLabels.showLegendKey = False
dn.height, dn.width = 10.1, 12.8
PN.add_chart(dn, 'N18')

# ---------------------------------------------------------------- cálculos novos (aba oculta)
GASTO_DIA = ('IF(FiltroConta="Todas as contas",SUMIFS(lValor,lData,{d},lTipo,"Despesa"),'
             'SUMIFS(lValor,lData,{d},lTipo,"Despesa",lMeio,FiltroConta))')
CL['A149'] = 'Dia a dia do mês escolhido (data da compra)'
for i, h in enumerate(['Dia', 'Data', 'Gasto no dia', 'Acumulado', 'Ritmo ideal']):
    CL.cell(149, 2 + i, h)
CL['A188'], CL['B188'] = 'Orçamento do mês', '=IF(SUM(gLimite)>0,SUM(gLimite),$D$22)'
CL['B188'].number_format = MOEDA
for k in range(31):
    r = 150 + k
    CL[f'B{r}'] = k + 1
    CL[f'C{r}'] = f'=IF(B{r}<=DAY(FimSel),IniSel+B{r}-1,0)'
    CL[f'C{r}'].number_format = DATA
    CL[f'D{r}'] = f'=IF(C{r}=0,0,{GASTO_DIA.format(d=f"C{r}")})'
    ant = '0' if k == 0 else f'E{r - 1}'
    CL[f'E{r}'] = f'=IF(OR(C{r}=0,C{r}>TODAY()),{ant},{ant}+D{r})'
    CL[f'F{r}'] = f'=$B$188*MIN(B{r},DAY(FimSel))/DAY(FimSel)'
    for col in 'DEF':
        CL[f'{col}{r}'].number_format = MOEDA
CL['A185'], CL['B185'] = 'Gasto até hoje (no mês escolhido)', '=MAX(E150:E180)'
CL['A186'], CL['B186'] = 'Dias que já passaram', '=IF(TODAY()>FimSel,DAY(FimSel),IF(TODAY()<IniSel,0,DAY(TODAY())))'
CL['A187'], CL['B187'] = 'Ritmo ideal até hoje', '=$B$188*B186/DAY(FimSel)'
for r in (185, 187):
    CL[f'B{r}'].number_format = MOEDA

# saúde financeira (nota de 0 a 100)
REN = 'IF(COUNTIF($D$20:$D$22,">0")=0,0,SUM($D$20:$D$22)/COUNTIF($D$20:$D$22,">0"))'
GAS = 'IF(COUNTIF($E$20:$E$22,">0")=0,0,SUM($E$20:$E$22)/COUNTIF($E$20:$E$22,">0"))'
DVA = q('Dívidas')
pilares = [
    ('Sobra do mês', 30, '=IF($D$22>0,$F$22/$D$22,0)', '=IF($D$22>0,MAX(0,MIN(30,B190/0.2*30)),0)',
     '=IF($D$22>0,"Sobra do mês: "&FIXED(B190*100,0)&"% (meta 20%)","Sobra do mês: sem entradas")',
     'Tente guardar 20% do que entra: separe esse valor no dia em que receber.'),
    ('Reserva de emergência', 25, f'=IF({GAS}>0,$B$42/{GAS},IF($B$42>0,6,0))', '=MIN(25,B191/6*25)',
     '="Reserva: "&FIXED(B191,1)&" de 6 meses de gastos"',
     'Monte sua reserva de emergência: o ideal é ter 6 meses de gastos guardados.'),
    ('Peso das dívidas', 15, f'=IF({REN}=0,IF({DVA}!$D${D1 + 3}>0,1,0),{DVA}!$D${D1 + 3}/{REN})',
     f'=IF(SUM({DVA}!$D${D0}:$D${D1})<=0,15,MAX(0,15*(1-B192/0.3)))',
     f'=IF(SUM({DVA}!$D${D0}:$D${D1})<=0,"Dívidas: nenhuma","Dívidas: "&FIXED(B192*100,0)&"% da renda")',
     'Ataque primeiro a dívida de maior juros (veja a aba Dívidas).'),
    ('Orçamento', 15, f"=IF(COUNTIF({q('Orçamento')}!$D${O0}:$D${O1},\">0\")=0,1,(COUNTIF({q('Orçamento')}!$I${O0}:$I${O1},\"✔*\")+COUNTIF({q('Orçamento')}!$I${O0}:$I${O1},\"⚠*\")*0.5)/COUNTIF({q('Orçamento')}!$D${O0}:$D${O1},\">0\"))",
     '=15*B193', f"=IF(COUNTIF({q('Orçamento')}!$I${O0}:$I${O1},\"✖*\")=0,\"Orçamento: tudo no limite\",\"Orçamento: \"&COUNTIF({q('Orçamento')}!$I${O0}:$I${O1},\"✖*\")&\" estourada(s)\")",
     'Reveja as categorias que passaram do limite na aba Orçamento.'),
    ('Contas em dia', 15, '=COUNTIF(lAlerta,"Atrasado")', '=MAX(0,15-5*B194)',
     '=IF(B194=0,"Contas: todas em dia","Contas: "&B194&" atrasada(s)")',
     'Pague as contas atrasadas primeiro para fugir de juros e multa.'),
]
CL['A189'] = 'Saúde financeira'
for i, h in enumerate(['Medida', 'Pontos', 'Máximo', 'Pilar', 'Detalhe', 'Dica', 'Falta']):
    CL.cell(189, 2 + i, h)
for i, (n, mx, med, pts, det, dica) in enumerate(pilares):
    r = 190 + i
    CL[f'B{r}'], CL[f'C{r}'], CL[f'D{r}'], CL[f'E{r}'], CL[f'F{r}'], CL[f'G{r}'] = med, pts, mx, n, det, dica
    CL[f'H{r}'] = f'=D{r}-C{r}'
    CL[f'B{r}'].number_format = '0.00'
    CL[f'C{r}'].number_format = '0'
CL['A196'], CL['B196'] = 'Nota', '=IF(AND($D$22=0,$E$22=0,$B$43=0),0,ROUND(SUM(C190:C194),0))'
CL['A197'], CL['B197'] = 'Classificação', ('=IF(AND($D$22=0,$E$22=0,$B$43=0),"Sem dados",IF(B196>=80,"Excelente",IF(B196>=60,"Boa",'
                                          'IF(B196>=40,"Atenção","Crítica"))))')
CL['A198'], CL['B198'] = 'Dica', ('=IF(B197="Sem dados","Lance suas contas, receitas e despesas para ver a sua nota.",'
                                  'IF(MAX(H190:H194)<=1,"Continue assim! Suas finanças estão equilibradas.",INDEX(G190:G194,MATCH(MAX(H190:H194),H190:H194,0))))')
CL['A200'] = 'Velocímetro'
gauge = [('Crítica', '=IF(B196<40,B196,0)'), ('Atenção', '=IF(AND(B196>=40,B196<60),B196,0)'), ('Boa', '=IF(AND(B196>=60,B196<80),B196,0)'),
         ('Excelente', '=IF(B196>=80,B196,0)'), ('Falta', '=100-B196'), ('Base', 100)]
for i, (t, f) in enumerate(gauge):
    CL[f'B{201 + i}'], CL[f'C{201 + i}'] = t, f

# cascata: do que entrou até o que sobrou
CL['A209'] = 'Cascata do mês'
cas = [('Entrou', '0', '=MAX(0,$D$22)'),
       ('Necessidades', '=MAX(0,$D$22-$C$114)', '=MAX(0,$D$22)-C211'),
       ('Desejos e outros', '=MAX(0,$D$22-$E$22)', '=MAX(0,$D$22-$C$114)-C212'),
       ('=IF($F$22>=0,"Sobrou","Faltou")', '0', '=ABS($F$22)')]
CL['B209'], CL['C209'], CL['D209'] = 'Etapa', 'Base', 'Valor'
for i, (t, b, v) in enumerate(cas):
    r = 210 + i
    CL[f'B{r}'], CL[f'C{r}'], CL[f'D{r}'] = t, (b if b.startswith('=') else int(b)), v
    CL[f'C{r}'].number_format = MOEDA
    CL[f'D{r}'].number_format = MOEDA

# anéis das caixinhas
CL['A219'] = 'Caixinhas (anéis)'
for i in range(4):
    r = 220 + i
    CL[f'B{r}'] = f'=Caixinhas!$B${X0 + i}'
    CL[f'C{r}'] = f'=N(Caixinhas!$N${X0 + i})'
    CL[f'D{r}'] = f'=1-C{r}'

def transparente(ch):
    ch.graphical_properties = GraphicalProperties(noFill=True, ln=LineProperties(noFill=True))
    ch.plot_area.graphicalProperties = GraphicalProperties(noFill=True, ln=LineProperties(noFill=True))

# ---------------------------------------------------------------- seção: calendário + saúde
PN.row_dimensions[34].height = 12
titulo_secao('D35', '="  Calendário de gastos · "&LOWER(Painel!$E$6)', 'L35')
titulo_secao('N35', '  Saúde financeira · nota de 0 a 100', 'V35')
area(PN, 'D36:L50', C['branco'])
area(PN, 'N36:V50', C['branco'])
PN.row_dimensions[36].height = 18
for i, dia in enumerate(['DOM', 'SEG', 'TER', 'QUA', 'QUI', 'SEX', 'SÁB']):
    col = chr(ord('D') + i)
    put(PN, f'{col}36', dia, 8, C['vermelho'] if i in (0, 6) else C['suave'], True, C['branco'], h='center')
put(PN, 'K36', 'SEMANA', 8, C['suave'], True, C['branco'], h='center')
PN.merge_cells('K36:L36')
BR = Side(style='medium', color='FFFFFF')
TILE = Border(left=BR, right=BR, top=BR, bottom=BR)
linhas_dia, linhas_val = [], []
for w in range(6):
    rd, rv = 37 + 2 * w, 38 + 2 * w
    linhas_dia.append(rd)
    linhas_val.append(rv)
    PN.row_dimensions[rd].height = 13
    PN.row_dimensions[rv].height = 22
    for j in range(7):
        col = chr(ord('D') + j)
        dt = f'(IniSel-WEEKDAY(IniSel)+{1 + w * 7 + j})'
        put(PN, f'{col}{rd}', f'=IF(MONTH({dt})=MONTH(IniSel),DAY({dt}),"")', 8, C['claro'], True, 'F1F5F9', '0', h='left', v='top', borda=TILE)
        put(PN, f'{col}{rv}', f'=IF(MONTH({dt})<>MONTH(IniSel),"",{GASTO_DIA.format(d=dt)})', 9, C['tinta'], True, 'F1F5F9',
            '"R$" #,##0;-"R$" #,##0;"·"', h='center', borda=TILE)
    put(PN, f'K{rd}', f'=IF(COUNT(D{rd}:J{rd})=0,"","Semana {w + 1}")', 7, C['suave'], fundo=C['branco'], h='center')
    PN.merge_cells(f'K{rd}:L{rd}')
    put(PN, f'K{rv}', f'=IF(COUNT(D{rd}:J{rd})=0,"",SUM(D{rv}:J{rv}))', 10, C['despesa'], True, C['branco'], MOEDA0, h='center')
    PN.merge_cells(f'K{rv}:L{rv}')
faixa_val = ' '.join(f'D{r}:J{r}' for r in linhas_val)
faixa_dia = ' '.join(f'D{r}:J{r}' for r in linhas_dia)
PN.conditional_formatting.add(faixa_val, ColorScaleRule(start_type='num', start_value=0, start_color='F0FDF4',
                                                        mid_type='percentile', mid_value=60, mid_color='FDE68A', end_type='max', end_color='F87171'))
PN.conditional_formatting.add(faixa_dia, FormulaRule(formula=['AND(D37<>"",DATE(YEAR(IniSel),MONTH(IniSel),N(D37))=TODAY())'],
                                                     font=Font(color='FFFFFF', bold=True), fill=fill(C['tinta'])))
PN.row_dimensions[49].height = 18
PN.row_dimensions[50].height = 16
put(PN, 'D49', (f'=IF(MAX({CA}!$D$150:$D$180)=0,"  Nenhum gasto neste mês","  Dia que mais gastou: "&MATCH(MAX({CA}!$D$150:$D$180),{CA}!$D$150:$D$180,0)'
                f'&"/"&RIGHT("0"&MONTH(IniSel),2)&" · R$ "&FIXED(MAX({CA}!$D$150:$D$180),2))'), 9, C['tinta'], True, C['branco'])
PN.merge_cells('D49:H49')
put(PN, 'I49', f'="Média: R$ "&FIXED(SUM({CA}!$D$150:$D$180)/DAY(FimSel),2)&" por dia"', 9, C['suave'], fundo=C['branco'], h='right')
PN.merge_cells('I49:L49')
put(PN, 'D50', '  Pela data da compra · quanto mais vermelho, mais gastou no dia · dia de hoje em destaque', 7, C['claro'], it=True, fundo=C['branco'])
PN.merge_cells('D50:L50')

# velocímetro
gc = DoughnutChart()
gc.add_data(Reference(CL, min_col=3, min_row=201, max_row=206), titles_from_data=False)
gc.set_categories(Reference(CL, min_col=2, min_row=201, max_row=206))
gc.firstSliceAng = 270
gc.holeSize = 64
for i, cor in enumerate(['EF4444', 'F59E0B', '84CC16', '16A34A', 'E2E8F0', None]):
    pt = DataPoint(idx=i)
    if cor:
        pt.graphicalProperties.solidFill = cor
        pt.graphicalProperties.line.solidFill = 'FFFFFF'
    else:
        pt.graphicalProperties.noFill = True
        pt.graphicalProperties.line.noFill = True
    gc.series[0].dPt.append(pt)
gc.legend = None
transparente(gc)
gc.height, gc.width = 8.0, 7.1
PN.add_chart(gc, 'N36')
put(PN, 'N40', f'={CA}!$B$196', 30, C['tinta'], True, C['branco'], '0', h='center', v='bottom')
PN.merge_cells('N40:R42')
put(PN, 'N43', 'de 100', 9, C['suave'], fundo=C['branco'], h='center')
PN.merge_cells('N43:R43')
put(PN, 'N44', f'={CA}!$B$197', 13, C['tinta'], True, C['branco'], h='center')
PN.merge_cells('N44:R44')
for txt, cor in [('Excelente', C['verde']), ('Boa', '65A30D'), ('Atenção', C['ambar']), ('Crítica', C['vermelho'])]:
    PN.conditional_formatting.add('N44', CellIsRule(operator='equal', formula=[f'"{txt}"'], font=Font(color=cor, bold=True)))
    PN.conditional_formatting.add('N40', FormulaRule(formula=[f'{CA}!$B$197="{txt}"'], font=Font(color=cor, bold=True)))
put(PN, 'N46', '0 · 40 · 60 · 80 · 100', 7, C['claro'], fundo=C['branco'], h='center')
PN.merge_cells('N46:R46')
put(PN, 'S36', 'COMO A NOTA É CALCULADA', 7, C['suave'], True, C['branco'])
PN.merge_cells('S36:V36')
for i in range(5):
    ra, rb = 37 + 2 * i, 38 + 2 * i
    cr = 190 + i
    put(PN, f'S{ra}', f'={CA}!$F${cr}', 7, C['suave'], fundo=C['branco'])
    PN.merge_cells(f'S{ra}:V{ra}')
    put(PN, f'S{rb}', f'=REPT("█",ROUND({CA}!$C${cr}/{CA}!$D${cr}*14,0))&REPT("░",14-ROUND({CA}!$C${cr}/{CA}!$D${cr}*14,0))', 8, '0D9488', fundo=C['branco'])
    PN.merge_cells(f'S{rb}:U{rb}')
    put(PN, f'V{rb}', f'=ROUND({CA}!$C${cr},0)&"/"&{CA}!$D${cr}', 10, C['tinta'], True, C['branco'], h='right')
    PN.conditional_formatting.add(f'S{rb}', FormulaRule(formula=[f'{CA}!$C${cr}/{CA}!$D${cr}<0.4'], font=Font(color=C['vermelho'])))
    PN.conditional_formatting.add(f'S{rb}', FormulaRule(formula=[f'{CA}!$C${cr}/{CA}!$D${cr}<0.75'], font=Font(color=C['ambar'])))
put(PN, 'N49', f'="  ➜ Dica: "&{CA}!$B$198', 9, '365314', True, 'F7FEE7', quebra=True)
PN.merge_cells('N49:V50')

# ---------------------------------------------------------------- seção: ritmo + cascata
PN.row_dimensions[51].height = 12
titulo_secao('D52', '  Ritmo de gastos do mês', 'L52')
titulo_secao('N52', '  Do que entrou até o que sobrou', 'V52')
area(PN, 'D53:L67', C['branco'])
area(PN, 'N53:V67', C['branco'])
PN.row_dimensions[53].height = 18
put(PN, 'D53', (f'=IF({CA}!$B$188=0,"  Defina limites em Categorias para ver o ritmo ideal","  Gastou R$ "&FIXED({CA}!$B$185,2)&" · ideal até agora R$ "'
                f'&FIXED({CA}!$B$187,2)&IF({CA}!$B$185<={CA}!$B$187,"  ✔ dentro do ritmo","  ⚠ acima do ritmo"))'), 9, C['tinta'], fundo=C['branco'])
PN.merge_cells('D53:L53')
PN.conditional_formatting.add('D53', FormulaRule(formula=['ISNUMBER(SEARCH("acima",D53))'], font=Font(color=C['vermelho'], bold=True)))
PN.conditional_formatting.add('D53', FormulaRule(formula=['ISNUMBER(SEARCH("dentro",D53))'], font=Font(color=C['verde'], bold=True)))
put(PN, 'N53', (f'="  Entrou R$ "&FIXED({CA}!$D$22,2)&" · saiu R$ "&FIXED({CA}!$E$22,2)&" · "&IF({CA}!$F$22>=0,"sobrou","faltou")'
                f'&" R$ "&FIXED(ABS({CA}!$F$22),2)'), 9, C['tinta'], fundo=C['branco'])
PN.merge_cells('N53:V53')
for r in range(54, 68):
    PN.row_dimensions[r].height = 18
rc2 = LineChart()
rc2.add_data(Reference(CL, min_col=5, min_row=149, max_row=180), titles_from_data=True)
rc2.add_data(Reference(CL, min_col=6, min_row=149, max_row=180), titles_from_data=True)
rc2.set_categories(Reference(CL, min_col=2, min_row=150, max_row=180))
rc2.series[0].graphicalProperties.line.solidFill = 'E0662F'
rc2.series[0].graphicalProperties.line.width = 32000
rc2.series[0].smooth = False
rc2.series[1].graphicalProperties.line.solidFill = '94A3B8'
rc2.series[1].graphicalProperties.line.width = 19000
rc2.series[1].graphicalProperties.line.dashStyle = 'dash'
rc2.legend.position = 't'
rc2.y_axis.numFmt = MOEDA0
rc2.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill='EEF2F7'))
rc2.x_axis.tickLblSkip = 3
rc2.height, rc2.width = 9.0, 12.8
PN.add_chart(rc2, 'D54')
wf = BarChart()
wf.type, wf.grouping, wf.overlap = 'col', 'stacked', 100
wf.add_data(Reference(CL, min_col=3, min_row=209, max_row=213), titles_from_data=True)
wf.add_data(Reference(CL, min_col=4, min_row=209, max_row=213), titles_from_data=True)
wf.set_categories(Reference(CL, min_col=2, min_row=210, max_row=213))
wf.series[0].graphicalProperties.noFill = True
wf.series[0].graphicalProperties.line.noFill = True
for i, cor in enumerate(['36B37E', '3B82F6', 'EC4899', '6366F1']):
    pt = DataPoint(idx=i)
    pt.graphicalProperties.solidFill = cor
    pt.graphicalProperties.line.solidFill = 'FFFFFF'
    wf.series[1].dPt.append(pt)
wf.series[1].dLbls = DataLabelList()
wf.series[1].dLbls.showVal = True
for att in ('showSerName', 'showCatName', 'showLegendKey', 'showPercent'):
    setattr(wf.series[1].dLbls, att, False)
wf.series[1].dLbls.numFmt = '"R$" #,##0'
wf.series[1].dLbls.position = 'inEnd'
wf.gapWidth = 45
wf.legend = None
wf.y_axis.numFmt = MOEDA0
wf.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill='EEF2F7'))
wf.height, wf.width = 9.0, 12.8
PN.add_chart(wf, 'N54')

# ---------------------------------------------------------------- seções antigas (50/30/20, alertas, maiores gastos, saldos, metas)
PN.row_dimensions[68].height = 12
titulo_secao('D69', '  Regra 50/30/20 · do que entrou no mês', 'L69')
titulo_secao('N69', '  Atenção agora', 'V69')
area(PN, 'D70:L76', C['branco'])
area(PN, 'N70:V76', C['branco'])
for i, (g, cor) in enumerate([('Necessidades', '3B82F6'), ('Desejos', 'EC4899'), ('Poupança', '36B37E')]):
    r = 70 + i * 2
    cr = 114 + i
    PN.row_dimensions[r].height = 18
    PN.row_dimensions[r + 1].height = 16
    meta = {'Necessidades': 'até 50%', 'Desejos': 'até 30%', 'Poupança': 'pelo menos 20%'}[g]
    put(PN, f'D{r}', f'  {g}', 10, C['tinta'], True, C['branco'])
    PN.merge_cells(f'D{r}:F{r}')
    put(PN, f'G{r}', f'={CAL}C{cr}', 10, C['tinta'], True, C['branco'], MOEDA, h='right')
    PN.merge_cells(f'G{r}:H{r}')
    put(PN, f'I{r}', f'={CAL}D{cr}', 11, cor, True, C['branco'], PCT, h='center')
    put(PN, f'J{r}', f'="meta {meta}"', 8, C['suave'], fundo=C['branco'])
    PN.merge_cells(f'J{r}:L{r}')
    put(PN, f'D{r + 1}', f'="  "&REPT("█",MIN(30,ROUND({CAL}D{cr}*30,0)))&REPT("░",MAX(0,30-ROUND({CAL}D{cr}*30,0)))', 7, cor, fundo=C['branco'])
    PN.merge_cells(f'D{r + 1}:L{r + 1}')
alertas = [
    ('COUNTIF(lAlerta,"Atrasado")', '"✖ "&COUNTIF(lAlerta,"Atrasado")&" conta(s) atrasada(s): R$ "&FIXED(SUMIF(lAlerta,"Atrasado",lValor),2)', '"✔ Nenhuma conta atrasada"'),
    ('COUNTIF(lAlerta,"Vence logo")', '"⚠ "&COUNTIF(lAlerta,"Vence logo")&" conta(s) vencem em até 3 dias: R$ "&FIXED(SUMIF(lAlerta,"Vence logo",lValor),2)', '"✔ Nada vence nos próximos 3 dias"'),
    ('COUNTIF(cSaldo,"<0")', '"✖ "&COUNTIF(cSaldo,"<0")&" conta(s) no negativo"', '"✔ Nenhuma conta no negativo"'),
    ('COUNTIF(kPct,">=0.8")', '"⚠ "&COUNTIF(kPct,">=0.8")&" cartão(ões) com mais de 80% do limite usado"', '"✔ Limites dos cartões sob controle"'),
    (f"COUNTIF({q('Orçamento')}!$I${O0}:$I${O1},\"✖*\")", f"\"✖ \"&COUNTIF({q('Orçamento')}!$I${O0}:$I${O1},\"✖*\")&\" categoria(s) passaram do limite\"", '"✔ Orçamento dentro dos limites"'),
    (f"COUNTIF({q('Contas fixas')}!$J${FX0}:$J${FX1},\"⚠*\")", f"\"⚠ \"&COUNTIF({q('Contas fixas')}!$J${FX0}:$J${FX1},\"⚠*\")&\" conta(s) fixa(s) venceram e não foram lançadas\"", '"✔ Contas fixas em dia"'),
    (f"COUNTIF({q('Previsão')}!$K${P0}:$K${P1},\"⚠*\")", '"⚠ Previsão de recebimentos: falta fechar o mês"', '"✔ Previsão de recebimentos em dia"'),
]
for i, (cond, sim, nao) in enumerate(alertas):
    r = 70 + i
    put(PN, f'N{r}', f'=IF({cond}>0,{sim},{nao})', 9, C['tinta'], fundo=C['branco'], h='left')
    PN.merge_cells(f'N{r}:V{r}')
PN.conditional_formatting.add('N70:N76', FormulaRule(formula=['LEFT(N70,1)="✖"'], font=Font(color=C['vermelho'], bold=True)))
PN.conditional_formatting.add('N70:N76', FormulaRule(formula=['LEFT(N70,1)="⚠"'], font=Font(color=C['ambar'], bold=True)))
PN.conditional_formatting.add('N70:N76', FormulaRule(formula=['LEFT(N70,1)="✔"'], font=Font(color=C['verde'])))
PN.row_dimensions[77].height = 12
titulo_secao('D78', '  Maiores gastos do mês', 'L78')
titulo_secao('N78', '  Saldo das contas', 'V78')
area(PN, 'D79:L85', C['branco'])
area(PN, 'N79:V85', C['branco'])
for k in range(6):
    r = 79 + k
    PN.row_dimensions[r].height = 19
    v = f'LARGE(lRank,{k + 1})'
    pos = f'MATCH({v},lRank,0)'
    put(PN, f'D{r}', f'=IF({v}>0,"  "&{k + 1}&". "&INDEX(lDesc,{pos}),"")', 10, C['tinta'], k == 0, C['branco'])
    PN.merge_cells(f'D{r}:G{r}')
    put(PN, f'H{r}', f'=IF({v}>0,INDEX(lCat,{pos})&" · "&DAY(INDEX(lData,{pos}))&"/"&RIGHT("0"&MONTH(INDEX(lData,{pos})),2),"")', 8, C['suave'], fundo=C['branco'])
    PN.merge_cells(f'H{r}:J{r}')
    put(PN, f'K{r}', f'=IF({v}>0,INDEX(lVP,{pos}),"")', 10, C['despesa'], True, C['branco'], MOEDA, h='right')
    PN.merge_cells(f'K{r}:L{r}')
    cv = f'LARGE({CAL}$D$120:$D$139,{k + 1})'
    cpos = f'MATCH({cv},{CAL}$D$120:$D$139,0)'
    put(PN, f'N{r}', f'=IF({cv}<-1E+14,"","  "&INDEX({CAL}$B$120:$B$139,{cpos}))', 10, C['tinta'], True, C['branco'])
    PN.merge_cells(f'N{r}:P{r}')
    put(PN, f'Q{r}', f'=IF({cv}<-1E+14,"",INDEX({CAL}$C$120:$C$139,{cpos}))', 10, C['tinta'], True, C['branco'], MOEDA, h='right')
    PN.merge_cells(f'Q{r}:R{r}')
    put(PN, f'S{r}', (f'=IF({cv}<-1E+14,"",IF(INDEX({CAL}$C$120:$C$139,{cpos})<=0,"",REPT("█",MAX(1,ROUND(INDEX({CAL}$C$120:$C$139,{cpos})/MAX({CAL}$C$120:$C$139)*12,0))))'
                      f'&" "&IF(INDEX({CAL}$E$120:$E$139,{cpos})="Guardado","guardado",""))'), 8, C['azul'], fundo=C['branco'])
    PN.merge_cells(f'S{r}:V{r}')
put(PN, 'D85', f'=IF(LARGE(lRank,1)=0,"  Nenhum gasto neste mês","")', 9, C['suave'], it=True, fundo=C['branco'])
PN.conditional_formatting.add('Q79:Q84', CellIsRule(operator='lessThan', formula=['0'], font=Font(color=C['vermelho'], bold=True)))
PN.row_dimensions[86].height = 12
titulo_secao('D87', '  Metas', 'V87')
area(PN, 'D88:V91', C['branco'])
metas = [
    (CARD[0], '◍ CAIXINHAS', f'=SUM(Caixinhas!$H${X0}:$H${X1})', f'="de "&FIXED(SUM(Caixinhas!$D${X0}:$D${X1}),0)&" · guardar "&FIXED(SUM(Caixinhas!$K${X0}:$K${X1}),2)&"/mês"', C['verde']),
    (CARD[1], '⛓ DÍVIDAS', f'=SUM({q("Dívidas")}!$D${D0}:$D${D1})', f'=IF(SUM({q("Dívidas")}!$D${D0}:$D${D1})<=0,"Sem dívidas cadastradas","Livre em: "&IF(ISNUMBER({q("Dívidas")}!$D${D1 + 5}),RIGHT("0"&MONTH({q("Dívidas")}!$D${D1 + 5}),2)&"/"&YEAR({q("Dívidas")}!$D${D1 + 5}),{q("Dívidas")}!$D${D1 + 5}))', C['vermelho']),
    (CARD[2], '◷ PREVISÃO: FALTA RECEBER', f'={q("Previsão")}!$F$7', f'=IF({q("Previsão")}!$F$7>0,"já conta na sobra prevista","Nada pendente neste mês")', '0D9488'),
    (CARD[3], '↻ CONTAS FIXAS A LANÇAR', f"={q('Contas fixas')}!$G${FX1 + 4}", f'=COUNTIF({q("Contas fixas")}!$J${FX0}:$J${FX1},"Falta*")+COUNTIF({q("Contas fixas")}!$J${FX0}:$J${FX1},"⚠*")&" conta(s) ainda não lançada(s)"', C['ambar']),
]
for grupo, rot, val, sub, cor in metas:
    a, b, c_, d = grupo
    PN.row_dimensions[88].height = 18
    PN.row_dimensions[89].height = 26
    PN.row_dimensions[90].height = 18
    put(PN, f'{a}88', rot, 8, C['suave'], True, C['branco'])
    PN.merge_cells(f'{a}88:{d}88')
    put(PN, f'{a}89', val, 15, cor, True, C['branco'], MOEDA, h='left')
    PN.merge_cells(f'{a}89:{d}89')
    put(PN, f'{a}90', sub, 8, C['suave'], fundo=C['branco'], h='left')
    PN.merge_cells(f'{a}90:{d}90')

# ---------------------------------------------------------------- seção: anéis das caixinhas
PN.row_dimensions[92].height = 12
titulo_secao('D93', '  Suas caixinhas', 'V93')
area(PN, 'D94:V101', C['branco'])
CORES_ANEL = ['36B37E', '3B82F6', 'F59E0B', 'EC4899']
for i, grupo in enumerate(CARD):
    a, b, c_, d = grupo
    xr = X0 + i
    an = DoughnutChart()
    an.add_data(Reference(CL, min_col=3, max_col=4, min_row=220 + i, max_row=220 + i), from_rows=True, titles_from_data=False)
    for j, cor in enumerate([CORES_ANEL[i], 'E2E8F0']):
        pt = DataPoint(idx=j)
        pt.graphicalProperties.solidFill = cor
        pt.graphicalProperties.line.solidFill = 'FFFFFF'
        an.series[0].dPt.append(pt)
    an.holeSize = 70
    an.firstSliceAng = 0
    an.legend = None
    transparente(an)
    an.height = an.width = 2.8
    PN.add_chart(an, f'{a}95')
    put(PN, f'{a}96', f'=IF(Caixinhas!$B${xr}="","",{CA}!$C${220 + i})', 12, C['tinta'], True, C['branco'], PCT, h='center')
    PN.merge_cells(f'{a}96:{b}98')
    put(PN, f'{a}94', f'=HYPERLINK("#Caixinhas!B{xr}",IF(Caixinhas!$B${xr}="","+ Nova caixinha",Caixinhas!$B${xr}))', 10, C['tinta'], True, C['branco'])
    PN.merge_cells(f'{a}94:{d}94')
    linhas_cx = [
        (96, f'=IF(Caixinhas!$B${xr}="","",Caixinhas!$H${xr})', 12, CORES_ANEL[i], True, MOEDA0),
        (97, f'=IF(Caixinhas!$B${xr}="","crie em Caixinhas","de R$ "&FIXED(N(Caixinhas!$D${xr}),0))', 8, C['suave'], False, None),
        (98, f'=IF(Caixinhas!$B${xr}="","","guardar R$ "&FIXED(Caixinhas!$K${xr},0)&"/mês")', 8, C['suave'], False, None),
        (99, f'=IF(Caixinhas!$B${xr}="","",IF(LEFT(Caixinhas!$P${xr},1)="★","★ Meta alcançada!",IF(LEFT(Caixinhas!$P${xr},1)="✔","✔ Mês em dia","⚠ Falta guardar")))', 8, C['tinta'], True, None),
    ]
    for r_, f_, t_, cor_, neg_, fmt_ in linhas_cx:
        put(PN, f'{c_}{r_}', f_, t_, cor_, neg_, C['branco'], fmt_, h='left')
        PN.merge_cells(f'{c_}{r_}:{d}{r_}')
    PN.conditional_formatting.add(f'{c_}99', FormulaRule(formula=[f'LEFT({c_}99,1)="⚠"'], font=Font(color=C['ambar'], bold=True)))
    PN.conditional_formatting.add(f'{c_}99', FormulaRule(formula=[f'OR(LEFT({c_}99,1)="✔",LEFT({c_}99,1)="★")'], font=Font(color=C['verde'], bold=True)))
for r in range(94, 102):
    PN.row_dimensions[r].height = 17
PN.row_dimensions[94].height = 22
PN.freeze_panes = None
PN.page_setup.orientation = 'portrait'
PN.page_setup.fitToWidth = 1
PN.page_setup.fitToHeight = 0
PN.sheet_properties.pageSetUpPr.fitToPage = True
PN.print_area = 'A1:W102'

# ---------------------------------------------------------------- capa
IN = W['Início']
area(IN, 'A1:P45', '0B1220')
IN.column_dimensions['A'].width = 3
for col in 'BCDEFGHIJKLMNO':
    IN.column_dimensions[col].width = 12.4
IMG.capa(f'{DIR}/capa.png', 1240, 600)
imagem(IN, f'{DIR}/capa.png', 'B', 2, 1240, 600)
IN.row_dimensions[1].height = 12
for r in range(2, 32):
    IN.row_dimensions[r].height = 15
IN.row_dimensions[32].height = 14
IN.row_dimensions[33].height = 36
botoes = [('B33:D33', '▶  COMEÇAR AQUI', 'Como usar', C['lima'], C['menu']),
          ('F33:H33', '▣  ABRIR O PAINEL', 'Painel', '0D9488', 'FFFFFF'),
          ('J33:L33', '+  NOVO LANÇAMENTO', None, '7C3AED', 'FFFFFF')]
for faixa, txt, aba, fundo_, cor in botoes:
    ini_ = faixa.split(':')[0]
    alvo = f'"#{q(aba)}!A1"' if aba else f'"#{LA}!B"&MIN({L1},COUNTA(lData)+{L0})'
    put(IN, ini_, f'=HYPERLINK({alvo},"{txt}")', 13, cor, True, fundo_, h='center')
    IN.merge_cells(faixa)
    for c in IN[faixa][0]:
        c.fill = fill(fundo_)
IN.row_dimensions[35].height = 20
put(IN, 'B35', '="Licenciado para: "&Painel!$T$6', 10, 'CBD5E1', True, '0B1220')
IN.merge_cells('B35:F35')
put(IN, 'H35', 'Para Microsoft Excel 2010 ou mais novo (Windows e Mac) · 100% fórmulas, sem macros', 9, '94A3B8', it=True, fundo='0B1220', h='right')
IN.merge_cells('H35:O35')
IN.sheet_view.zoomScale = 85


# gráficos de outras abas (posições)
KC.add_chart(ch, f'K{K1 + 3}')
DV.add_chart(dc, f'F{D1 + 2}')

# ================================================================== Como usar
CU = W['Como usar']
topo(CU, 'Como usar', 'Como usar', 'Em 5 minutos a planilha está pronta. Siga os passos na ordem.', 'livro', '94A3B8', largura=1000)
CU.column_dimensions['B'].width = 6
CU.column_dimensions['C'].width = 30
CU.column_dimensions['D'].width = 100
passos = [
    ('Contas', 'Cadastre suas contas', 'Nome, tipo (conta corrente, poupança, investimento, dinheiro) e o saldo de hoje. Poupança e investimento contam como "guardado".', '3B82F6'),
    ('Cartões', 'Cadastre seus cartões', 'Limite e os dias de fechamento e vencimento. A planilha joga cada compra na fatura certa sozinha.', '8C78E8'),
    ('Categorias', 'Revise as categorias', 'Já vêm prontas. Ajuste o limite por mês e o grupo (necessidades, desejos, poupança). Para autônomo, marque as receitas variáveis em "Entra na previsão".', 'EC4899'),
    ('Contas fixas', 'Cadastre as contas fixas', 'Aluguel, luz, internet, salário… A planilha avisa o que ainda não foi lançado no mês e já desconta da sobra prevista.', 'F59E0B'),
    ('Lançamentos', 'Lance o dia a dia', 'Uma linha por gasto ou recebimento. Compra parcelada no cartão: valor total + nº de parcelas. Conta futura: situação "A pagar"; quando pagar, troque para "Pago".', 'C6F24E'),
    ('Painel', 'Acompanhe no Painel', 'Escolha o mês, o ano e a conta: todos os números e gráficos mudam. Veja a sobra prevista, quanto pode gastar por dia e os alertas.', 'C6F24E'),
    ('Previsão', 'Ganha sem valor fixo?', 'Em Previsão, diga quanto espera receber por mês. Cada recebimento abate o que falta. No fim do mês, feche: "recebi" ou "não recebi".', '14B8A6'),
    ('Caixinhas', 'Guarde com objetivo', 'Crie caixinhas (reserva, viagem, IPVA). Para guardar, lance uma Transferência para a poupança e escolha a caixinha.', '36B37E'),
    ('Dívidas', 'Saia das dívidas', 'Cadastre saldo, juros e quanto paga por mês. A planilha mostra quando termina, quanto de juros vai pagar e qual atacar primeiro.', 'DC2626'),
]
r = 5
for i, (aba, tit, txt, cor) in enumerate(passos):
    IMG.passo(f'{DIR}/passo{i + 1}.png', i + 1, '#' + cor, 44)
    im = XLImage(f'{DIR}/passo{i + 1}.png')
    im.width = im.height = 34
    CU.add_image(im, f'B{r}')
    CU.row_dimensions[r].height = 22
    CU.row_dimensions[r + 1].height = 30
    put(CU, f'C{r}', f'=HYPERLINK("#{q(aba)}!A1","{tit}  ›")', 12, C['tinta'], True)
    put(CU, f'C{r + 1}', txt, 10, C['suave'], v='top', quebra=True)
    CU.merge_cells(f'C{r + 1}:D{r + 1}')
    r += 3
put(CU, f'C{r}', 'Dicas de quem entende de Excel', 12, C['tinta'], True)
dicas = [
    'Não apague as colunas cinzas: são as fórmulas que fazem tudo funcionar. Elas ficam agrupadas (botão + no topo da aba Lançamentos).',
    'Para limpar o exemplo, apague só as células amarelas (dados). As fórmulas continuam prontas.',
    'Use a mesma descrição da conta fixa no lançamento (ex.: "Aluguel") para ela aparecer como "✔ Lançada".',
    'Pagamento de fatura: tipo "Pagamento de fatura", conta de onde saiu o dinheiro e, em Destino, o cartão.',
    'Transferência entre suas contas não é gasto: use o tipo "Transferência" com a conta de origem e a de destino.',
    'Rendimento da poupança ou diferença no saldo: tipo "Ajuste de saldo" (valor positivo ou negativo).',
    'Feita para o Microsoft Excel 2010 ou mais novo (Windows e Mac). No Google Planilhas as listas, os ícones e alguns gráficos não funcionam.',
]
for i, t in enumerate(dicas):
    put(CU, f'C{r + 1 + i}', '•  ' + t, 10, C['tinta'], quebra=True, v='top')
    CU.merge_cells(f'C{r + 1 + i}:D{r + 1 + i}')
    CU.row_dimensions[r + 1 + i].height = 20

# ================================================================== dados de exemplo
if EXEMPLO:
    random.seed(7)
    contas = [('Conta principal', 'Conta corrente', 1850), ('Conta freelas', 'Conta corrente', 620), ('Carteira', 'Dinheiro', 180), ('Poupança', 'Poupança', 3000),
              ('Investimentos', 'Investimento', 5200)]
    for i, (n, t, s) in enumerate(contas):
        CO[f'B{CT0 + i}'], CO[f'C{CT0 + i}'], CO[f'D{CT0 + i}'] = n, t, s
    cartoes = [('Cartão Roxo', 4500, 3, 10), ('Cartão Laranja', 2500, 25, 5)]
    for i, (n, lim, fe, ve) in enumerate(cartoes):
        KC[f'B{K0 + i}'], KC[f'C{K0 + i}'], KC[f'D{K0 + i}'], KC[f'E{K0 + i}'] = n, lim, fe, ve
    CART = {n: (fe, ve) for n, _, fe, ve in cartoes}
    HOJE = date(2026, 12, 13)

    def fatura_idx(d, cartao):
        fe, ve = CART[cartao]
        return d.year * 12 + d.month - 1 + (1 if d.day >= fe else 0) + (1 if ve <= fe else 0)

    L = []
    def lanc(d, desc, tipo, cat, meio, valor, sit=None, dest=None, parc=None, cx=None, obs=None):
        if sit is None:
            if tipo in ('Receita',):
                sit = 'Recebido' if d <= HOJE else 'A receber'
            elif tipo == 'Despesa' and meio not in CART:
                sit = 'Pago' if d <= HOJE else 'A pagar'
            elif tipo in ('Transferência', 'Pagamento de fatura'):
                sit = 'Pago' if d <= HOJE else 'A pagar'
            else:
                sit = None
        L.append(dict(d=d, desc=desc, tipo=tipo, cat=cat, meio=meio, dest=dest, parc=parc, valor=round(valor, 2), sit=sit, cx=cx, obs=obs))

    freelas = {7: [1200, 900], 8: [800, 650], 9: [1500, 450, 380], 10: [1100, 600], 11: [950, 950], 12: [700, 500]}
    for mes in range(7, 13):
        D = lambda dia: date(2026, mes, dia)
        lanc(D(5), 'Salário', 'Receita', 'Salário', 'Conta principal', 3200)
        for j, v in enumerate(freelas[mes]):
            lanc(D(8 + j * 7), ['Site para cliente', 'Manutenção de site', 'Arte para redes sociais'][j % 3], 'Receita', 'Freelas e serviços', 'Conta freelas', v)
        lanc(D(5), 'Aluguel', 'Despesa', 'Moradia', 'Conta principal', 1350)
        lanc(D(8), 'Água', 'Despesa', 'Contas da casa', 'Conta principal', random.choice([62.4, 71.9, 68.3, 75.1]), sit='A pagar' if mes == 12 else None)
        lanc(D(15), 'Luz', 'Despesa', 'Contas da casa', 'Conta principal', random.choice([148.7, 163.2, 171.9, 155.4]))
        lanc(D(20), 'Internet', 'Despesa', 'Contas da casa', 'Conta principal', 99.90)
        lanc(D(12), 'Celular', 'Despesa', 'Contas da casa', 'Cartão Laranja', 59.90)
        lanc(D(10), 'Academia', 'Despesa', 'Saúde', 'Cartão Roxo', 99.00)
        lanc(D(15), 'Streaming', 'Despesa', 'Assinaturas', 'Cartão Roxo', 55.90)
        lanc(D(18), 'Parcela do empréstimo', 'Despesa', 'Dívidas e empréstimos', 'Conta principal', 380)
        lanc(D(1), 'Saque para a carteira', 'Transferência', None, 'Conta principal', 150, dest='Carteira')
        lanc(D(6), 'Reserva de emergência', 'Transferência', None, 'Conta principal', 300, dest='Poupança', cx='Reserva de emergência')
        lanc(D(6), 'Viagem', 'Transferência', None, 'Conta freelas', 200, dest='Investimentos', cx='Viagem Nordeste')
        if mes >= 8:
            lanc(D(9), 'IPVA', 'Transferência', None, 'Conta freelas', 100, dest='Poupança', cx='IPVA 2027')
        for dia in (3, 10, 17, 24):
            if D(dia) <= HOJE:
                lanc(D(dia), 'Mercado', 'Despesa', 'Mercado', 'Cartão Roxo' if dia != 17 else 'Conta principal', random.uniform(170, 310))
        lanc(D(13), 'Feira', 'Despesa', 'Mercado', 'Carteira', random.uniform(45, 75))
        for dia in random.sample(range(1, 28), 4):
            if D(dia) <= HOJE:
                lanc(D(dia), random.choice(['iFood', 'Pizzaria', 'Restaurante', 'Lanchonete']), 'Despesa', 'Restaurantes e delivery', 'Cartão Laranja', random.uniform(35, 95))
        for dia in random.sample(range(1, 28), 5):
            if D(dia) <= HOJE:
                lanc(D(dia), 'Uber', 'Despesa', 'Transporte', 'Cartão Laranja', random.uniform(16, 38))
        if D(21) <= HOJE:
            lanc(D(21), random.choice(['Cinema', 'Show', 'Passeio']), 'Despesa', 'Lazer', 'Cartão Roxo', random.uniform(60, 140))
        lanc(D(11), 'Farmácia', 'Despesa', 'Saúde', 'Carteira' if mes % 2 else 'Cartão Roxo', random.uniform(28, 85))
        if mes in (8, 11):
            lanc(D(22), 'Cabeleireiro', 'Despesa', 'Beleza e cuidados', 'Conta freelas', 90)
        lanc(D(25), 'Transferência para a conta principal', 'Transferência', None, 'Conta freelas', 600, dest='Conta principal') if D(25) <= HOJE else None
    lanc(date(2026, 9, 15), 'Geladeira', 'Despesa', 'Compras', 'Cartão Roxo', 2400, parc=10)
    lanc(date(2026, 10, 20), 'Passagem aérea', 'Despesa', 'Lazer', 'Cartão Laranja', 1200, parc=6)
    lanc(date(2026, 11, 28), 'Tênis', 'Despesa', 'Compras', 'Cartão Roxo', 480, parc=3)
    lanc(date(2026, 12, 6), 'Presentes de Natal', 'Despesa', 'Presentes', 'Cartão Laranja', 350, parc=2)
    lanc(date(2026, 12, 9), 'Conserto do celular', 'Despesa', 'Imprevistos', 'Cartão Roxo', 180)
    lanc(date(2026, 11, 30), 'Rendimento da poupança', 'Ajuste de saldo', None, 'Poupança', 18.4)
    # faturas: soma das parcelas de cada mês, paga no vencimento
    for cartao, (fe, ve) in CART.items():
        tot = {}
        for x in L:
            if x['meio'] != cartao or x['tipo'] != 'Despesa':
                continue
            i0 = fatura_idx(x['d'], cartao)
            n = x['parc'] or 1
            for p in range(n):
                tot[i0 + p] = tot.get(i0 + p, 0) + round(x['valor'] / n, 2)
        for idx, v in sorted(tot.items()):
            dv_ = date(idx // 12, idx % 12 + 1, ve)
            if dv_ <= HOJE:
                lanc(dv_, f'Fatura {cartao}', 'Pagamento de fatura', None, 'Conta principal' if cartao == 'Cartão Roxo' else 'Conta freelas', v, dest=cartao)
    L.sort(key=lambda x: (x['d'], x['tipo'] != 'Receita'))
    for i, x in enumerate(L):
        r = L0 + i
        LS[f'B{r}'] = x['d']
        LS[f'C{r}'] = x['desc']
        LS[f'D{r}'] = x['tipo']
        if x['cat']:
            LS[f'E{r}'] = x['cat']
        LS[f'F{r}'] = x['meio']
        if x['dest']:
            LS[f'G{r}'] = x['dest']
        if x['parc']:
            LS[f'H{r}'] = x['parc']
        LS[f'I{r}'] = x['valor']
        if x['sit']:
            LS[f'J{r}'] = x['sit']
        if x['cx']:
            LS[f'K{r}'] = x['cx']
    print('lançamentos de exemplo:', len(L))
    fixas = [('Aluguel', 'Despesa', 'Moradia', 'Conta principal', 5, 1350), ('Água', 'Despesa', 'Contas da casa', 'Conta principal', 8, 70), ('Luz', 'Despesa', 'Contas da casa', 'Conta principal', 15, 160),
             ('Internet', 'Despesa', 'Contas da casa', 'Conta principal', 20, 99.9), ('Celular', 'Despesa', 'Contas da casa', 'Cartão Laranja', 12, 59.9),
             ('Academia', 'Despesa', 'Saúde', 'Cartão Roxo', 10, 99), ('Streaming', 'Despesa', 'Assinaturas', 'Cartão Roxo', 15, 55.9),
             ('Parcela do empréstimo', 'Despesa', 'Dívidas e empréstimos', 'Conta principal', 18, 380), ('Salário', 'Receita', 'Salário', 'Conta principal', 5, 3200),
             ('Seguro do carro', 'Despesa', 'Transporte', 'Conta principal', 22, 145)]
    for i, (n, t, cat, meio, dia, v) in enumerate(fixas):
        r = FX0 + i
        FX[f'B{r}'], FX[f'C{r}'], FX[f'D{r}'], FX[f'E{r}'], FX[f'F{r}'], FX[f'G{r}'], FX[f'H{r}'] = n, t, cat, meio, dia, v, date(2026, 12 if n == 'Seguro do carro' else 7, 1)
    PV['C7'], PV['C8'] = 2000, date(2026, 7, 1)
    fecho = {date(2026, 8, 1): 'Fechado - não recebi', date(2026, 10, 1): 'Fechado - não recebi', date(2026, 11, 1): 'Fechado - recebi'}
    for i in range(P1 - P0 + 1):
        d = PV[f'B{P0 + i}'].value
        if d in fecho:
            PV[f'J{P0 + i}'] = fecho[d]
    PV[f'C{P0 + 11}'] = 1800   # dezembro: previsão menor só neste mês
    cxs = [('Reserva de emergência', 'Reserva de emergência', 15000, date(2027, 12, 1), 3000), ('Viagem Nordeste', 'Objetivo', 6000, date(2027, 7, 1), 1000),
           ('IPVA 2027', 'Conta anual', 1200, date(2027, 1, 1), 500)]
    for i, (n, t, m, d, ja) in enumerate(cxs):
        r = X0 + i
        CX[f'B{r}'], CX[f'C{r}'], CX[f'D{r}'], CX[f'E{r}'], CX[f'F{r}'] = n, t, m, d, ja
    dvs = [('Empréstimo pessoal', 'Banco', 3950, 0.035, 380), ('Acordo do cartão antigo', 'Loja', 1200, 0, 150), ('Cheque especial', 'Banco', 0, 0.08, 0)]
    for i, (n, cr, s, j, p) in enumerate(dvs):
        r = D0 + i
        DV[f'B{r}'], DV[f'C{r}'], DV[f'D{r}'], DV[f'E{r}'], DV[f'F{r}'] = n, cr, s, j, p
    PN['E6'], PN['H6'] = 'Dezembro', 2026
else:
    PN['E6'], PN['H6'] = 'Dezembro', 2026


# ajustes finais em todos os gráficos (Excel desenha certo)
for ws in wb.worksheets:
    for ch in ws._charts:
        ch.roundedCorners = False
        if ch.legend is not None:
            ch.legend.overlay = False
        if getattr(ch, 'x_axis', None) is not None and not isinstance(ch, DoughnutChart):
            ch.x_axis.delete = False
            ch.y_axis.delete = False
# ícones de tendência
OR.conditional_formatting.add(f'G{O0}:G{O1}', IconSetRule('3Symbols', 'num', [0, 0.8, 1.0001], showValue=True, reverse=True))
RA.conditional_formatting.add('E9:E20', IconSetRule('3Arrows', 'num', [-1E+12, 0, 0.01], showValue=True))
desenhar_banners()
wb.active = 0
wb.calculation.fullCalcOnLoad = True
wb.save(SAIDA)
print('ok', SAIDA)
