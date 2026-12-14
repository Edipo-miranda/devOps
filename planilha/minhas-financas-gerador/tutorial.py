"""Fotos explicativas da planilha Minhas Finanças: um print de cada aba com números e a explicação de cada número.
Uso: python3 tutorial.py <pasta_saida>"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter
import imagens as I

BASE = os.path.dirname(os.path.abspath(__file__))
SAIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'tutorial-fotos')
os.makedirs(SAIDA, exist_ok=True)
W, H = 1920, 1080
BRANCO = (255, 255, 255)
CINZA = (190, 200, 220)

_hd = None
def fonte_img(nome):
    """Imagem de origem. painel1/2/3 são faixas do Painel em alta resolução."""
    global _hd
    if nome.startswith('painel'):
        if _hd is None:
            _hd = Image.open(f'{BASE}/shots/painel-hd.png').convert('RGB')
        a, b = {'painel1': (0, .372), 'painel2': (.37, .72), 'painel3': (.70, 1)}[nome]
        w, h = _hd.size
        return _hd.crop((0, int(a * h), w, int(b * h)))
    if nome.startswith('shots:'):
        return Image.open(f'{BASE}/shots/{nome[6:]}.png').convert('RGB')
    return Image.open(f'{BASE}/tut/s_{nome}.png').convert('RGB')

def quebrar(d, txt, f, largura):
    linhas, atual = [], ''
    for p in txt.split():
        t = (atual + ' ' + p).strip()
        if d.textlength(t, font=f) <= largura:
            atual = t
        else:
            linhas.append(atual); atual = p
    if atual:
        linhas.append(atual)
    return linhas

def bolinha(d, cx, cy, r, n, cor):
    d.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), fill=BRANCO)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=cor)
    escuro = sum(cor) > 480
    d.text((cx, cy + 1), str(n), font=I.fonte('black', int(r * 1.15)), fill=I.ESCURO if escuro else BRANCO, anchor='mm')

def cabecalho(img, passo, titulo, sub, icone, cor):
    d = ImageDraw.Draw(img)
    I.brilho(img, int(W * .9), 40, 260, cor, 90)
    s = 96
    x, y = 60, 34
    d.rounded_rectangle((x, y, x + s, y + s), radius=26, fill=cor)
    I.icone(d, icone, x + s * .14, y + s * .14, s * .72, I.ESCURO, cor)
    f = I.fonte('bold', 22)
    txt = f'PASSO {passo}' if isinstance(passo, int) else passo
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle((x + s + 30, y + 2, x + s + 30 + tw + 36, y + 38), radius=18, fill=cor)
    d.text((x + s + 48, y + 20), txt, font=f, fill=I.ESCURO if sum(cor) > 480 else BRANCO, anchor='lm')
    d.text((x + s + 30 + tw + 56, y + 20), titulo, font=I.fonte('black', 44), fill=BRANCO, anchor='lm')
    d.text((x + s + 32, y + 70), sub, font=I.fonte('med', 26), fill=CINZA, anchor='lm')
    # marca no canto
    fm = I.fonte('bold', 22)
    d.text((W - 60, 60), 'Minhas Finanças', font=fm, fill=BRANCO, anchor='rm')
    d.text((W - 60, 92), 'planilha para Excel', font=I.fonte('med', 18), fill=CINZA, anchor='rm')

def pagina(arquivo, passo, titulo, sub, icone, cor_hex, origem, corte, marcas, nota=None):
    """corte e marcas em % da imagem de origem: (x0, y0, x1, y1). marcas: [(caixa, título, texto), ...]"""
    cor = I.hexrgb(cor_hex) if cor_hex != '0B1220' else I.LIMA
    img = I.gradiente(W, H, (9, 14, 28), (16, 22, 44), (34, 28, 84)).convert('RGBA')
    I.brilho(img, 140, H - 60, 420, cor, 40)
    cabecalho(img, passo, titulo, sub, icone, cor)
    src = fonte_img(origem)
    sw, sh = src.size
    x0, y0, x1, y1 = corte
    foto = src.crop((int(sw * x0 / 100), int(sh * y0 / 100), int(sw * x1 / 100), int(sh * y1 / 100)))
    fw, fh = foto.size
    n = len(marcas)
    larga = fw / fh >= 1.75
    TOPO = 170
    if larga:
        cols = 3 if n <= 6 else 4
        linhas_itens = math.ceil(n / cols)
        alt_itens = 150 * linhas_itens + (60 if nota else 0)
        maxw, maxh = W - 120, H - TOPO - alt_itens - 70
    else:
        maxw, maxh = 1180, H - TOPO - 60 - (70 if nota else 0)
    k = min(maxw / fw, maxh / fh)
    pw, ph = int(fw * k), int(fh * k)
    px = (W - pw) // 2 if larga else 60 + (maxw - pw) // 2
    py = TOPO
    if larga:
        bloco = ph + 46 + linhas_itens * 150 + (64 if nota else 0)
        py = TOPO + max(0, (H - 30 - TOPO - bloco) // 2)
    # sombra + foto
    s = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((px + 8, py + 20, px + pw + 8, py + ph + 20), radius=18, fill=(0, 0, 0, 160))
    img.alpha_composite(s.filter(ImageFilter.GaussianBlur(24)))
    ft = foto.resize((pw, ph), Image.LANCZOS)
    m = Image.new('L', (pw, ph), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=18, fill=255)
    img.paste(ft, (px, py), m)
    # destaques: escurece o resto de leve e contorna cada área
    def conv(c):
        a, b, c_, d_ = c
        fx = lambda v: px + (v - x0) / (x1 - x0) * pw
        fy = lambda v: py + (v - y0) / (y1 - y0) * ph
        return (max(px + 3, fx(a)), max(py + 3, fy(b)), min(px + pw - 3, fx(c_)), min(py + ph - 3, fy(d_)))
    caixas = [conv(m[0]) for m in marcas]
    dentro = [len(m) > 3 for m in marcas]
    esq = [len(m) > 3 and m[3] == 'esq' for m in marcas]
    veu = Image.new('RGBA', img.size, (0, 0, 0, 0))
    dv = ImageDraw.Draw(veu)
    dv.rounded_rectangle((px, py, px + pw, py + ph), radius=18, fill=(10, 16, 30, 55))
    for c in caixas:
        dv.rounded_rectangle(c, radius=10, fill=(0, 0, 0, 0))
    img.alpha_composite(veu)
    d = ImageDraw.Draw(img)
    for c in caixas:
        d.rounded_rectangle(c, radius=10, outline=cor, width=3)
    r = 24
    for i, c in enumerate(caixas, 1):
        cx = c[0] + r + 14 if esq[i - 1] else min(max((c[0] + c[2]) / 2, px + r + 6), px + pw - r - 6)
        cy = c[1] - r + 4
        if dentro[i - 1] or cy < py + r + 6:
            cy = c[1] + r + 8
        bolinha(d, cx, cy, r, i, cor)
    # explicações
    ft_t, ft_b = I.fonte('bold', 27), I.fonte('med', 22)
    def item(x, y, largura, i, tit, txt):
        bolinha(d, x + 22, y + 20, 20, i, cor)
        tx = x + 58
        yy = y
        for ln in quebrar(d, tit, ft_t, largura - 58):
            d.text((tx, yy), ln, font=ft_t, fill=BRANCO); yy += 33
        yy += 4
        for ln in quebrar(d, txt, ft_b, largura - 58):
            d.text((tx, yy), ln, font=ft_b, fill=CINZA); yy += 29
        return yy
    if larga:
        gy = py + ph + 46
        cw = (W - 120) // cols
        for i, (_, tit, txt, *_x) in enumerate(marcas, 1):
            col, lin = (i - 1) % cols, (i - 1) // cols
            item(60 + col * cw, gy + lin * 150, cw - 30, i, tit, txt)
        ny = gy + linhas_itens * 150 + 4
    else:
        x = 60 + maxw + 50
        largura = W - x - 50
        y = TOPO + 6
        # espaçamento proporcional à altura disponível
        for i, (_, tit, txt, *_x) in enumerate(marcas, 1):
            y = item(x, y, largura, i, tit, txt) + (26 if n > 5 else 40)
        ny = H - 100
    if nota:
        fn = I.fonte('semi', 24)
        tw = d.textlength(nota, font=fn)
        nx = 60
        d.rounded_rectangle((nx, ny, nx + tw + 90, ny + 50), radius=25, fill=(44, 52, 96))
        d.text((nx + 26, ny + 25), '★', font=I.fonte('bold', 24), fill=cor, anchor='lm')
        d.text((nx + 62, ny + 25), nota, font=fn, fill=BRANCO, anchor='lm')
    img.convert('RGB').save(os.path.join(SAIDA, arquivo), optimize=True)
    print(arquivo)

AMARELO = 'Células amarelas são para você preencher; o resto a planilha calcula sozinha.'

PAGINAS = [
    ('01-inicio.png', 'COMEÇO', 'Início', 'A capa da planilha: botões para ir direto ao que importa', 'estrela', 'C6F24E', 'inicio', (0, 0, 100, 100), [
        ((5, 38, 47, 77), 'O que a planilha faz', 'Painel, cartões, contas fixas, previsão, orçamento, caixinhas, dívidas e nota de saúde.'),
        ((1, 84, 23, 92), 'Começar aqui', 'Abre o "Como usar" com o passo a passo para deixar tudo pronto em 5 minutos.'),
        ((29, 84, 51, 92), 'Abrir o painel', 'Vai direto para o resumo do mês com gráficos e números.'),
        ((57, 84, 79, 92), 'Novo lançamento', 'Leva para a próxima linha livre de Lançamentos.'),
    ], None),
    ('02-categorias.png', 1, 'Categorias', 'Deixe as categorias do seu jeito (opcional)', 'tag', 'EC4899', 'categorias', (0, 0, 100, 95), [
        ((0, 23, 22, 93), 'Nome', 'Troque ou acrescente categorias. Elas aparecem nas listas de Lançamentos.'),
        ((22, 23, 30, 93), 'Tipo', 'Despesa ou Receita: a lista de categorias muda conforme o tipo do lançamento.'),
        ((30, 23, 46, 76), 'Grupo 50/30/20', 'Necessidades ou Desejos. Usado na regra 50/30/20 do Orçamento.'),
        ((46, 23, 60, 76), 'Limite por mês', 'Quanto quer gastar no máximo. O Orçamento avisa quando passar.'),
        ((60, 77, 72, 93), 'Entra na previsão?', 'Marque "Sim" nas receitas que variam (freela, vendas) para a Previsão.'),
        ((72, 23, 89, 76), 'Gasto no mês', 'Automático: quanto já foi gasto em cada categoria no mês do Painel.'),
    ], AMARELO),
    ('03-contas.png', 2, 'Contas e saldos', 'Cadastre onde o seu dinheiro fica', 'banco', '3B82F6', 'contas', (0, 0, 100, 92), [
        ((0, 44, 34, 81), 'Conta, tipo e saldo inicial', 'O nome da conta e quanto tinha nela no dia em que começou a usar a planilha.'),
        ((34, 44, 64, 81), 'Entradas, saídas e saldo atual', 'Calculados sozinhos a partir dos lançamentos.'),
        ((64, 44, 70, 81), 'Grupo', 'Dia a dia ou Guardado (poupança e investimento).'),
        ((70, 44, 85, 81), 'Parte do total', 'Quanto do seu dinheiro está em cada conta.'),
        ((85, 44, 99.5, 81), 'Situação', 'Avisa se alguma conta ficou no negativo.'),
    ], AMARELO),
    ('04-cartoes.png', 3, 'Cartões de crédito', 'Fatura certa de cada mês, limite e melhor dia de compra', 'cartao', '8C78E8', 'cartoes', (0, 0, 100, 100), [
        ((0, 20, 33, 56), 'Cartão, limite e datas', 'Preencha o dia de fechamento e o de vencimento de cada cartão.'),
        ((33, 20, 60, 56), 'Fatura do mês', 'Cada compra cai sozinha na fatura certa, inclusive as parceladas.'),
        ((60, 20, 92, 56), 'Limite usado', 'Quanto já usou, quanto está livre e a barra de uso do limite.'),
        ((92, 20, 100, 56), 'Melhor dia', 'Comprando a partir desse dia, a compra só vence no mês seguinte.'),
        ((0, 61, 68, 99), 'Próximas faturas', 'O que já está comprometido nos próximos 6 meses.'),
        ((76, 61, 100, 99), 'Gráfico', 'Limite usado x disponível de cada cartão.'),
    ], None),
    ('05-contas-fixas.png', 4, 'Contas fixas', 'O que se repete todo mês e se já foi lançado', 'repetir', 'F59E0B', 'contas-fixas', (0, 0, 100, 90), [
        ((0, 31, 45, 85), 'O que é e onde paga', 'Descrição, despesa ou receita, categoria e conta ou cartão.'),
        ((45, 31, 71, 85), 'Dia, valor e período', 'Dia do vencimento, valor, mês de início e, se tiver, o fim.'),
        ((71, 31, 82, 85), 'Situação neste mês', 'Fica "Lançada" quando existe um lançamento com a MESMA descrição.'),
        ((82, 31, 90, 85), 'Ainda não lançado', 'O que falta lançar. Entra na sobra prevista do Painel.'),
        ((90, 31, 100, 85), 'Próximo vencimento', 'A próxima data de cada conta, para não esquecer.'),
    ], None),
    ('06-lancamentos.png', 5, 'Lançamentos', 'O dia a dia: tudo que entra e sai em uma linha', 'lista', 'C6F24E', 'shots:lancamentos', (0, 0, 100, 62), [
        ((0, 20.5, 18, 61.5), 'Data e descrição', 'Quando foi e o que foi.'),
        ((18, 20.5, 25, 61.5), 'Tipo', 'Despesa, Receita, Transferência ou Pagamento de fatura.'),
        ((25, 20.5, 35, 61.5), 'Categoria', 'A lista muda sozinha conforme o tipo escolhido.'),
        ((35, 20.5, 53, 61.5), 'Conta ou cartão', 'De onde saiu. Destino só para transferências.'),
        ((53, 20.5, 63.6, 61.5), 'Parcelas e valor', 'Compra parcelada no cartão: valor total + nº de parcelas.'),
        ((63.6, 20.5, 69, 61.5), 'Situação', 'Pago/recebido ou ainda a pagar/a receber.'),
        ((69, 20.5, 80, 61.5), 'Caixinha', 'Para guardar dinheiro em um objetivo.'),
        ((88.5, 20.5, 99.8, 61.5), 'Automático', 'Mês em que a compra conta (fatura) e alerta de erro.'),
    ], None),
    ('07-previsao.png', 6, 'Previsão de recebimentos', 'Para autônomo: quanto prevê, quanto entrou e quanto falta', 'maleta', '14B8A6', 'previsao', (0, 0, 100, 100), [
        ((0, 26, 21, 35), 'Previsão padrão', 'Quanto espera receber por mês e a partir de quando.'),
        ((35, 22, 100, 36), 'Resumo', 'Falta receber, quanto costuma receber e valor sugerido.'),
        ((12, 44, 20, 99), 'Só este mês', 'Mude o previsto de um mês só, sem mexer no padrão.'),
        ((29, 44, 51, 99), 'Recebido e falta', 'Soma as receitas marcadas "Entra na previsão" em Categorias.'),
        ((51, 44, 70, 99), 'Progresso', 'Quanto do previsto já entrou no mês.'),
        ((70, 44, 100, 99), 'Fechamento', 'No fim do mês escolha "recebi" ou "não recebi": o que faltava sai da conta.'),
    ], None),
    ('08-orcamento.png', 7, 'Orçamento do mês', 'Limite por categoria e a regra 50/30/20', 'alvo', 'E0662F', 'orcamento', (0, 0, 100, 96), [
        ((0, 21, 22, 26), 'Mês', 'É o mesmo mês escolhido no Painel.'),
        ((0, 27, 58, 40), 'Regra 50/30/20', 'Até 50% da renda em necessidades, até 30% em desejos e 20% guardado.'),
        ((25, 46, 53, 94), 'Limite e gasto', 'Limite vem de Categorias. Mostra quanto ainda cabe.'),
        ((53, 46, 71, 94), '% usado', 'Bolinha e barra: verde dentro, amarelo perto, vermelho estourou.'),
        ((75, 46, 90, 94), 'Situação', 'Dentro, perto do limite ou estourou.'),
        ((90, 46, 100, 94), 'Média 3 meses', 'Compare com o que costuma gastar.'),
    ], None),
    ('09-caixinhas.png', 8, 'Caixinhas', 'Dinheiro separado para cada objetivo', 'cofrinho', '36B37E', 'caixinhas', (0, 0, 100, 85), [
        ((0, 46, 31.6, 81), 'Objetivo e meta', 'Nome, tipo, valor da meta e até quando quer juntar.'),
        ((31.6, 46, 47.7, 81), 'Já guardado', 'O que já tinha antes, o que guardou pela planilha e o total.'),
        ((47.7, 46, 62.9, 81), 'Falta e por mês', 'Quanto falta, meses até a data e quanto guardar por mês.'),
        ((62.9, 46, 73.9, 81), 'Este mês', 'Quanto guardou e quanto ainda falta guardar no mês.'),
        ((73.9, 46, 99.8, 81), 'Progresso', 'Barra da meta e aviso do que falta.'),
    ], 'Para guardar: lance uma Transferência para a poupança e escolha a caixinha.'),
    ('10-dividas.png', 9, 'Sair das dívidas', 'Quanto deve, quando acaba e qual pagar primeiro', 'corrente', 'DC2626', 'shots:dividas', (0, 0, 100, 92), [
        ((0, 49, 23.6, 86), 'Dívida e credor', 'O nome da dívida e com quem é.'),
        ((23.6, 49, 46.2, 86), 'Saldo, juros e parcela', 'Quanto deve hoje, juros ao mês e quanto paga por mês.'),
        ((46.2, 49, 76.5, 86), 'Prazo e custo', 'Meses para quitar, quando termina e quanto ainda vai pagar de juros.'),
        ((76.5, 49, 99.8, 86), 'Ordem de ataque', 'Primeiro a de maior juros (método avalanche). Saldo zero = quitada!'),
    ], 'Embaixo: total que deve, quanto paga por mês, gráfico e quando fica livre das dívidas.'),
    ('11-painel-topo.png', 10, 'Painel', 'O resumo do mês: escolha o mês e veja tudo mudar', 'painel', 'C6F24E', 'painel1', (0, 16, 100, 56), [
        ((1, 18, 15.5, 72), 'Menu', 'Clique para ir a qualquer aba.'),
        ((18, 17.5, 72, 21.5), 'Mês, ano e conta', 'Escolha aqui. Todos os números e gráficos acompanham.'),
        ((60, 25, 99, 29), 'Frase do mês', 'Resumo automático: quanto sobrou e quanto falta para a meta.'),
        ((17, 28.5, 99, 41.5), 'Números do mês', 'Entradas, saídas, resultado e quanto guardou.'),
        ((38, 42.5, 56, 55.5), 'Sobra prevista', 'Saldo + a receber − contas fixas e faturas que faltam.'),
        ((60, 42.5, 78, 55.5), 'Pode gastar por dia', 'A sobra dividida pelos dias que faltam no mês.'),
    ], None),
    ('12-painel-graficos.png', 11, 'Painel · gráficos', 'De onde veio e para onde foi o dinheiro', 'grafico', 'C6F24E', 'painel1', (16, 56, 100, 100), [
        ((17, 57, 58, 99.5), 'Entradas x saídas', 'Os últimos 12 meses lado a lado.'),
        ((60, 57, 99.5, 99.5), 'Para onde foi', 'Quanto cada categoria levou do seu dinheiro no mês.'),
    ], None),
    ('13-painel-saude.png', 12, 'Painel · calendário e nota', 'Em que dia gastou mais e como está sua saúde financeira', 'calendario', 'C6F24E', 'painel2', (16, 3, 100, 48), [
        ((17, 7, 48, 41), 'Calendário de gastos', 'Quanto gastou em cada dia. Mais vermelho = mais gasto.'),
        ((48, 8, 56.5, 36), 'Total da semana', 'Soma de cada semana do mês.'),
        ((17, 42, 56.5, 46.5), 'Dia que mais gastou', 'E a média de gastos por dia.'),
        ((60, 7, 80, 37), 'Nota de 0 a 100', 'Saúde financeira: boa, atenção ou crítica.'),
        ((80, 8, 99.5, 37), 'Como a nota é feita', 'Sobra, reserva, dívidas, orçamento e contas em dia.'),
        ((60, 41.5, 99.5, 47), 'Dica', 'Uma sugestão do que melhorar primeiro.'),
    ], None),
    ('14-painel-ritmo.png', 13, 'Painel · ritmo do mês', 'Está gastando rápido demais?', 'relogio', 'C6F24E', 'painel2', (16, 49, 100, 95), [
        ((17, 56.5, 56.5, 94), 'Ritmo de gastos', 'Linha laranja: o que gastou. Tracejada: o ritmo ideal para o mês.', 'esq'),
        ((17, 52.5, 52, 55.5), 'Aviso', 'Mostra se está acima ou abaixo do ritmo.'),
        ((60, 56.5, 99.5, 94), 'Do que entrou até o que sobrou', 'Entrou, necessidades, desejos e o que sobrou no fim.', 'dentro'),
    ], None),
    ('15-painel-alertas.png', 14, 'Painel · alertas e metas', 'O que precisa da sua atenção agora', 'sobe', 'C6F24E', 'painel3', (16, 0, 100, 100), [
        ((17, 0.5, 56.5, 25), 'Regra 50/30/20', 'Quanto da renda foi para cada grupo.'),
        ((60, 0.5, 99.5, 25), 'Atenção agora', 'Contas atrasadas, a vencer, limites e orçamento.'),
        ((17, 29, 56.5, 53), 'Maiores gastos', 'Os 6 maiores gastos do mês.'),
        ((60, 29, 99.5, 53), 'Saldo das contas', 'Quanto tem em cada conta.'),
        ((17, 57, 99.5, 74), 'Metas', 'Caixinhas, dívidas, previsão e contas fixas.'),
        ((17, 77, 99.5, 99.5), 'Suas caixinhas', 'Quanto já juntou de cada objetivo.'),
    ], None),
    ('16-resumo-do-ano.png', 15, 'Resumo do ano', 'Mês a mês: entrou, saiu, sobrou e guardou', 'grafico', '6366F1', 'resumo-do-ano', (0, 0, 100, 100), [
        ((3, 22, 18, 28), 'Ano', 'Escolha o ano que quer ver.'),
        ((0, 32, 30, 81), 'Entradas e saídas', 'Cada mês do ano, com seta de subiu ou desceu.'),
        ((30, 32, 54, 81), 'Resultado e acumulado', 'Quanto sobrou, quanto guardou e o total acumulado.'),
        ((0, 86, 30, 99.5), 'Médias', 'Média de entradas e saídas, melhor e pior mês.'),
        ((57, 30, 100, 90), 'Gráfico do ano', 'Entradas x saídas e a linha do acumulado.'),
    ], None),
]

if __name__ == '__main__':
    so = sys.argv[2:] if len(sys.argv) > 2 else None
    for p in PAGINAS:
        if so and not any(p[0].startswith(x) for x in so):
            continue
        pagina(*p)
