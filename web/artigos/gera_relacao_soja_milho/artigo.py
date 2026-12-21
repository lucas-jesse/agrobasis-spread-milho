# Monta o artigo "Relação soja/milho" (AgroBasis, dezembro de 2026)
import json, re
import graf as G

CSS = open('/home/claude/estudo/css_head.html').read()
SLUG = 'relacao-soja-milho-estudo-safra-2027'
URL = f'https://agrobasis.com.br/analises/{SLUG}/'
TITULO = 'Relação soja/milho em 2,88: o que 15 anos de dados dizem sobre a safra 2027'
SEO_T = 'Relação soja/milho: estudo de 15 anos e safra 2027 | AgroBasis'
DESC = 'A relação soja/milho em Chicago chegou a 2,88, percentil 98 em 10 anos. Estudo com 15 anos de dados, estoques, área de 2027 nos EUA e o reflexo no Brasil.'
DATA = '2026-12-21'


def chart(tit, sub, g, fonte, legenda=None):
    leg = ''
    if legenda:
        leg = '<div class="abp-legend">' + ''.join(
            f'<span class="abp-legend-item"><span class="abp-legend-dot" style="background:{c};"></span> {t}</span>'
            for t, c in legenda) + '</div>'
    return (f'<div class="abp-chart-card">\n<div class="abp-chart-title">{tit}</div>\n<div class="abp-chart-sub">{sub}</div>\n'
            f'{leg}{g}\n<div class="abp-chart-caption">{fonte}</div>\n</div>')


def cta(h, p, url, botao='Acessar o painel'):
    return (f'<div class="abp-cta-box">\n<h3>{h}</h3>\n<p>{p}</p>\n'
            f'<a href="{url}" class="abp-cta-btn">{botao} <i data-lucide="arrow-right"></i></a>\n</div>')


FCME = 'Fonte: CME Group (CBOT), fechamentos diários via TradingView · Elaboração: AgroBasis'

anos = list(range(2016, 2027))
feb = [2.29, 2.57, 2.57, 2.39, 2.36, 2.59, 2.43, 2.33, 2.48, 2.24, 2.40]
darea = [-2.04, 4.39, -0.16, -5.06, 2.63, 0.35, 2.50, -4.74, 2.99, -5.54, 3.20]

SECOES = [
    ('hoje', 'A relação soja/milho hoje, em 6 números'),
    ('conceito', 'O que é a relação soja/milho e como ler'),
    ('historia', '15 anos de relação soja/milho em Chicago'),
    ('2026', 'Por que a relação disparou em 2026'),
    ('fundamentos', 'O que os estoques dizem: a relação está esticada'),
    ('episodios', 'O que aconteceu nas outras vezes acima de 2,8'),
    ('area-2027', 'Safra nova e a briga por área nos EUA em 2027'),
    ('brasil', 'E no Brasil? A relação nas praças e na safra 2026/27'),
    ('tese', 'A tese e os cenários para 2027'),
    ('faq', 'Perguntas frequentes'),
]

FAQ = [
    ('O que é a relação soja/milho?',
     'É o preço da soja dividido pelo preço do milho, com os dois na mesma unidade (centavos de dólar por bushel em Chicago, ou reais por saca no físico). Ela mede quantas vezes a soja vale mais que o milho e serve como indicador da rentabilidade relativa das duas culturas. Para a decisão de plantio nos EUA, usa-se a safra nova: soja novembro dividida por milho dezembro do mesmo ano.'),
    ('Qual é a relação soja/milho hoje?',
     'No fechamento de 18/12/2026, a relação no primeiro vencimento da CBOT (março/2027) estava em 2,88, percentil 98 dos últimos 10 anos e a maior desde novembro de 2023. Na safra nova americana (soja novembro/2027 dividida por milho dezembro/2027), estava em 2,56, contra média de 2,41 na mesma data dos 11 anos anteriores.'),
    ('Relação acima de 2,5 significa que a soja vai cair?',
     'Não necessariamente. Desde 2011, quando a relação esteve acima de 2,8, ela estava menor seis meses depois em 87% dos dias, e o ajuste veio mais pela queda da soja (−5,3% em média) do que pela alta do milho (+2,1%). Mas houve exceções, como 2013/14, quando o estoque de soja dos EUA era o mais apertado em décadas e a relação seguiu alta por mais de um ano. É uma estatística histórica, não uma previsão.'),
    ('Como a relação soja/milho afeta a área plantada nos EUA em 2027?',
     'Relações de safra nova acima de 2,45 em fevereiro costumam vir com aumento da área de soja em relação à de milho. Em dezembro de 2026, a relação de safra nova está em 2,56, os orçamentos da Universidade de Illinois mostram vantagem de US$ 114 a 140 por acre para a soja e a CoBank fala em até 1 milhão de acres a mais de soja. A confirmação vem com o Prospective Plantings do USDA, no fim de março de 2027.'),
    ('A relação de Chicago vale para o Brasil?',
     'Vale como direção, não como número. No físico brasileiro, o milho tem frete e mercado próprios, então cada praça tem seu nível normal: perto de 2,0 em Passo Fundo e 2,5 em Sorriso. Em 10/12/2026, a relação estava no percentil 88 a 98 das praças acompanhadas pelo AgroBasis desde 2020, o mesmo sinal de Chicago.'),
    ('Onde acompanhar a relação soja/milho todos os dias?',
     'No painel Relação entre culturas do AgroBasis, atualizado a cada pregão após o fechamento de Chicago. Ele traz a relação no primeiro vencimento e na safra nova, o histórico desde 2011, a comparação com a mesma data dos anos anteriores e a relação por vencimento.'),
]

toc = '\n'.join(f'      <li><a href="#{a}">{t}</a></li>' for a, t in SECOES)

corpo = f'''
<div class="abp-article">
<div class="abp-narrow">

  <div class="abp-breadcrumb">
    <a href="/">Início</a> &nbsp;›&nbsp;
    <a href="/analises/">Análises</a> &nbsp;›&nbsp;
    Relação soja/milho
  </div>

  <div class="abp-badge"><i data-lucide="scale"></i> Estudo · Soja e Milho</div>
  <h1 class="abp-h1">{TITULO}</h1>
  <p class="abp-lead">A soja nunca valeu tanto em relação ao milho desde 2023. Em Chicago, a relação entre as duas chegou a 2,88, e no físico brasileiro o sinal é o mesmo. Este estudo usa 15 anos de preços, os balanços do USDA e a área plantada nos EUA para responder três perguntas: por que a relação subiu, se ela se sustenta e o que muda para a safra 2027.</p>
  <div class="abp-meta">Por Lucas Jesse · Publicado em 21 de dezembro de 2026 · Dados de 18/12/2026 · Leitura de 12 min</div>

  <div class="abp-toc">
    <div class="abp-toc-title">Neste artigo</div>
    <ol>
{toc}
    </ol>
  </div>

  <h2 class="abp-h2" id="hoje">A relação soja/milho hoje, em 6 números</h2>
  <p class="abp-p">Antes da análise, o retrato de 18 de dezembro de 2026. Todos os números de Chicago usam o fechamento da CBOT; os do Brasil, preços físicos de 10 de dezembro.</p>

  <table class="abp-table">
    <thead><tr><th>Indicador</th><th>Valor</th><th>Leitura</th></tr></thead>
    <tbody>
      <tr><td><b>Relação no 1º vencimento</b> (março/2027)</td><td>2,88</td><td>Percentil 98 em 10 anos; maior desde nov/2023</td></tr>
      <tr><td><b>Relação de safra nova</b> (nov/27 ÷ dez/27)</td><td>2,56</td><td>Média de 2,41 na mesma data dos 11 anos anteriores</td></tr>
      <tr><td><b>Relação da safra 2028</b> (contratos de 2028)</td><td>2,47 a 2,51</td><td>O próprio mercado já precifica a volta à média</td></tr>
      <tr><td><b>Soja e milho em 12 meses</b> (1º vencimento)</td><td>+19,5% e −0,7%</td><td>A alta veio toda da soja</td></tr>
      <tr><td><b>Relação "justa" pelos estoques</b></td><td>2,34 a 2,52</td><td>Modelos com estoque/consumo de EUA e mundo</td></tr>
      <tr><td><b>Relação no físico brasileiro</b></td><td>2,43 a 3,21</td><td>Percentil 88 a 98 por praça desde 2020</td></tr>
    </tbody>
  </table>

  <div class="abp-pullquote">A tese deste estudo: a relação em 2,88 é o retrato de duas histórias de demanda opostas, não de escassez de soja. Pelos estoques, ela está esticada, e o próprio mercado futuro já precifica a correção, que tende a vir pela área de soja nos EUA em 2027.</div>

  <h2 class="abp-h2" id="conceito">O que é a relação soja/milho e como ler</h2>
  <p class="abp-p">A relação soja/milho é o preço da soja dividido pelo preço do milho, os dois em centavos de dólar por bushel. Com a soja a US$ 12,69 e o milho a US$ 4,41, a soja vale 2,88 vezes o milho. Como as duas culturas disputam a mesma terra no Meio-Oeste americano, a relação funciona como termômetro da rentabilidade relativa: quanto maior, mais atraente fica a soja frente ao milho.</p>

  <div class="abp-formula-box">
    <span class="abp-formula-code">Relação soja/milho = preço da soja ÷ preço do milho</span>
    <p class="abp-p" style="margin:10px 0 0 0;font-size:14px;">Safra nova americana: soja novembro ÷ milho dezembro do mesmo ano. Primeiro vencimento: contratos mais próximos de cada grão.</p>
  </div>

  <p class="abp-p">Há duas leituras diferentes, e confundi-las é o erro mais comum:</p>
  <ul class="abp-list">
    <li><b>Primeiro vencimento (safra velha):</b> mostra o equilíbrio entre os estoques que existem hoje. Responde à pergunta "qual grão está relativamente mais caro agora".</li>
    <li><b>Safra nova (novembro sobre dezembro):</b> é a que o produtor americano olha para decidir o que plantar. Responde à pergunta "qual grão vai ganhar área". Os meses que mais pesam são fevereiro e março, antes do plantio.</li>
  </ul>
  <p class="abp-p">As faixas de referência variam por fonte, mas convergem. A Universidade de Illinois mostra média do preço anual pouco acima de 2,5 desde a metade dos anos 1970. A Universidade Purdue calcula 2,42 desde 2007. Na série diária da CBOT desde 2011, a mediana é 2,47. Na prática, o mercado trata a faixa de 2,2 a 2,5 como equilíbrio: acima dela, vantagem relativa da soja; abaixo, do milho.</p>

  <h2 class="abp-h2" id="historia">15 anos de relação soja/milho em Chicago</h2>
  <p class="abp-p">O gráfico abaixo mostra a média de cada ano (traço) e o intervalo entre a mínima e a máxima (linha vertical). Em 15 anos, a relação passou só 9% do tempo acima do nível atual. Os picos anteriores tiveram causas claras: 2013 e 2014 (3,28 em junho de 2014, o recorde da série), com o estoque de soja dos EUA no menor nível em décadas depois da seca de 2012; 2016 e 2017, com a soja puxada pela demanda chinesa e o milho afundado em safras recordes; e 2023, com a safra recorde de milho dos EUA derrubando o milho.</p>

  {chart('Relação soja/milho em Chicago, 2011 a 2026', 'Média anual (traço), mínima e máxima do ano (linha), 1º vencimento', G.g_anual(), FCME)}

  <p class="abp-p">Duas observações. Primeiro, a relação não tem tendência de longo prazo: ela oscila em torno de 2,5 porque, quando se afasta muito, a área plantada reage. Segundo, a média de 2026, de 2,62, empata com a de 2020 e só fica abaixo de 2014, 2016 e 2017, e o ano termina no ponto mais alto, 2,88.</p>

  <h2 class="abp-h2" id="2026">Por que a relação disparou em 2026</h2>
  <p class="abp-p">Em fevereiro de 2025, a relação estava em 2,09, o milho relativamente caro. Em 22 meses, subiu para 2,88. O detalhe que importa: nos últimos 12 meses, a soja no primeiro vencimento subiu de US$ 10,62 para US$ 12,69 (+19,5%), enquanto o milho ficou praticamente parado, de US$ 4,45 para US$ 4,41 (−0,7%). Não foi o milho que caiu; foi a soja que andou sozinha.</p>

  {chart('Relação soja/milho mês a mês', 'Fechamento do último pregão de cada mês, 1º vencimento, jan/2025 a 18/12/2026', G.g_24m(), FCME)}

  <h3 class="abp-h3">O lado da soja: a China voltou para os EUA mais cedo</h3>
  <ul class="abp-list">
    <li><b>Compras chinesas antecipadas:</b> até 3 de dezembro, a China tinha 19,8 milhões de toneladas de soja americana compradas para 2026/27, contra 4 milhões um ano antes (USDA Export Sales). As vendas totais dos EUA chegavam a 75% da projeção do USDA, contra 66% na média.</li>
    <li><b>Estoque americano curto mesmo com safra recorde:</b> os EUA colheram 4,57 bilhões de bushels (124,5 milhões de toneladas), recorde, e ainda assim o USDA projeta estoque final de 8,17 milhões de toneladas, só 6,5% do consumo mais exportação.</li>
    <li><b>Esmagamento e biocombustível:</b> o esmagamento americano segue em expansão, sustentado pela política de biodiesel e diesel renovável.</li>
  </ul>

  <h3 class="abp-h3">O lado do milho: oferta grande e fundos vendidos</h3>
  <ul class="abp-list">
    <li><b>Exportação americana cortada:</b> no WASDE de dezembro, o USDA reduziu a exportação de milho dos EUA em 100 milhões de bushels, para 80,6 milhões de toneladas, e elevou o estoque final para 47,2 milhões (11,5% do uso).</li>
    <li><b>América do Sul cheia:</b> a Conab projeta 147,6 milhões de toneladas de milho no Brasil em 2026/27, e a Argentina caminha para uma safra grande.</li>
    <li><b>Fundos do lado vendido:</b> os fundos (managed money, CFTC) estavam vendidos em 186.190 contratos de milho em 16/12, enquanto seguiam comprados em 124.382 contratos de soja.</li>
  </ul>

  {cta('Acompanhe a relação soja/milho todos os dias', 'Primeiro vencimento, safra nova, histórico desde 2011 e a relação por vencimento, atualizados após cada pregão de Chicago.', '/dashboards/relacao-entre-culturas/')}

  <h2 class="abp-h2" id="fundamentos">O que os estoques dizem: a relação está esticada</h2>
  <p class="abp-p">Se a relação mede qual grão está relativamente mais escasso, ela deveria acompanhar a relação entre os estoques das duas culturas. Testamos isso com o balanço do USDA de 2011/12 a 2025/26: a média da relação em cada ano-safra (setembro a agosto) contra o estoque sobre consumo da soja dividido pelo do milho, nos EUA e no mundo.</p>

  <table class="abp-table">
    <thead><tr><th>Safra</th><th>Relação média</th><th>Estoque/uso EUA soja · milho</th><th>Estoque/uso mundo soja · milho</th></tr></thead>
    <tbody>
      <tr><td>2013/14</td><td>2,98</td><td>2,7% · 9,2%</td><td>22,9% · 22,6%</td></tr>
      <tr><td>2016/17</td><td>2,74</td><td>7,2% · 15,7%</td><td>28,8% · 32,4%</td></tr>
      <tr><td>2018/19</td><td>2,33</td><td>23,4% · 15,7%</td><td>33,1% · 29,1%</td></tr>
      <tr><td>2020/21</td><td>2,53</td><td>5,7% · 8,3%</td><td>26,9% · 25,7%</td></tr>
      <tr><td>2023/24</td><td>2,71</td><td>8,3% · 11,8%</td><td>30,0% · 25,6%</td></tr>
      <tr><td>2025/26</td><td>2,56</td><td>7,3% · 12,7%</td><td>28,9% · 23,7%</td></tr>
      <tr><td><b>2026/27</b> (até 18/12)</td><td><b>2,66</b> (hoje 2,88)</td><td><b>6,5% · 11,5%</b></td><td><b>28,0% · 21,6%</b></td></tr>
    </tbody>
  </table>

  <p class="abp-p">A leitura muda conforme o recorte. <b>Nos EUA</b>, a soja está de fato mais apertada que o milho (6,5% contra 11,5%), o que justifica uma relação acima da média. <b>No mundo</b>, o quadro é o inverso: o estoque de milho sobre consumo, de 21,6%, é o menor desde 2012/13, enquanto o de soja, de 28,0%, está perto da média da década. Globalmente, quem está mais justo é o milho.</p>
  <p class="abp-p">Os dois modelos simples (regressão linear da relação média do ano contra a razão entre os estoques) apontam para uma relação de equilíbrio de <b>2,52 pelo balanço americano</b> (correlação de −0,41) e <b>2,34 pelo balanço mundial</b> (correlação de −0,62). Com 15 safras, são estimativas grosseiras, mas as duas ficam bem abaixo de 2,88.</p>

  <div class="abp-note"><b>Ponto central:</b> a distância entre 2,88 e a faixa de 2,34 a 2,52 não vem dos estoques. Vem do fluxo: a China antecipou compras nos EUA e os fundos se posicionaram comprados em soja e vendidos em milho. Fluxo muda mais rápido que estoque, e é aí que mora o risco de quem trata 2,88 como novo normal.</div>

  <h2 class="abp-h2" id="episodios">O que aconteceu nas outras vezes acima de 2,8</h2>
  <p class="abp-p">Desde 2011, a relação no primeiro vencimento cruzou 2,8 cinco vezes antes de 2026. Em todas, estava abaixo do ponto de entrada um ano depois, mas o caminho variou bastante.</p>

  <table class="abp-table">
    <thead><tr><th>Cruzou 2,8 em</th><th>Pico (até 6 meses)</th><th>6 meses depois</th><th>12 meses depois</th><th>Como ajustou</th></tr></thead>
    <tbody>
      <tr><td>ago/2013</td><td>3,18</td><td>3,00</td><td>2,81</td><td>Soja seguiu firme; milho caiu</td></tr>
      <tr><td>mai/2016</td><td>3,16</td><td>2,88</td><td>2,60</td><td>Os dois caíram</td></tr>
      <tr><td>ago/2017</td><td>2,95</td><td>2,76</td><td>2,44</td><td>Os dois subiram, milho um pouco mais</td></tr>
      <tr><td>jul/2020</td><td>2,86</td><td>2,53</td><td>2,47</td><td>Alta forte dos dois, milho mais</td></tr>
      <tr><td>ago/2023</td><td>2,99</td><td>2,76</td><td>2,58</td><td>Soja caiu mais que o milho</td></tr>
    </tbody>
  </table>

  <p class="abp-p">Olhando todos os pregões desde 2011, e não só os cruzamentos, o padrão aparece com mais força:</p>
  <ul class="abp-list">
    <li><b>Acima de 2,8:</b> seis meses depois, a relação estava menor em 87% dos dias, em média 6,9% abaixo. A soja caiu 5,3% em média e o milho subiu 2,1%.</li>
    <li><b>Entre 2,5 e 2,8:</b> a relação caiu em 72% dos casos, em média 4,1%, e o ajuste veio mais pela alta do milho (+6,2%).</li>
    <li><b>Abaixo de 2,2:</b> o inverso. A relação subiu em 76% dos casos, com o milho caindo 8,3% em média.</li>
  </ul>
  <p class="abp-p">Uma ressalva de método: dias seguidos se sobrepõem, então o número efetivo de episódios independentes é pequeno (cinco acima de 2,8). A estatística mostra a força da volta à média, não o momento nem o caminho. Em 2013/14, por exemplo, a relação continuou acima de 2,8 por mais de um ano, porque o estoque de soja dos EUA era de apenas 2,7% do uso.</p>

  <h2 class="abp-h2" id="area-2027">Safra nova e a briga por área nos EUA em 2027</h2>
  <p class="abp-p">O mecanismo que traz a relação de volta é a área plantada. Quando a soja de safra nova paga relativamente mais em fevereiro, o produtor americano troca milho por soja, a oferta de soja cresce no ano seguinte e a relação cede. O gráfico mostra isso de 2016 a 2026: a barra é a variação da área de soja menos a variação da área de milho nos EUA, e o número embaixo é a média da relação de safra nova em fevereiro daquele ano.</p>

  {chart('Relação de safra nova em fevereiro e troca de área nos EUA', 'Variação da área colhida de soja menos a de milho, em milhões de hectares; abaixo, a relação nov/dez média de fevereiro', G.g_area(anos, feb, darea), 'Fonte: USDA PSD (área colhida), CME Group (CBOT) · Elaboração: AgroBasis', [('Soja ganhou área do milho', '#1E4812'), ('Milho ganhou área da soja', '#A17149')])}

  <p class="abp-p">A correlação entre as duas séries é de 0,59: positiva e relevante, mas longe de perfeita. As exceções explicam o porquê:</p>
  <ul class="abp-list">
    <li><b>2018:</b> relação de 2,57 em fevereiro, mas as tarifas chinesas sobre a soja americana, anunciadas em abril, frearam a expansão.</li>
    <li><b>2019:</b> as enchentes impediram o plantio em milhões de acres, independentemente da relação.</li>
    <li><b>2026:</b> relação de apenas 2,40 em fevereiro e, mesmo assim, a área plantada de soja subiu 5,65 milhões de acres, para 86,9 milhões, e a de milho caiu 1,94 milhão, para 96,8 milhões (USDA NASS). Pesaram a rotação depois da safra recorde de milho de 2025 e o custo de fertilizantes, que pune mais o milho.</li>
  </ul>

  <h3 class="abp-h3">O que o mercado sinaliza para 2027</h3>
  <p class="abp-p">A relação de safra nova está em 2,56, acima de 8 dos 11 anos anteriores na mesma data (só 2017, 2018 e 2021 estavam mais altos em meados de dezembro). E não é só o preço: o custo ainda favorece a soja.</p>
  <ul class="abp-list">
    <li><b>Universidade de Illinois (farmdoc, 8/12/2026):</b> os orçamentos para 2027 projetam retorno negativo para o milho em todas as regiões do estado e vantagem da soja de US$ 114 a 140 por acre, maior que a de agosto (US$ 40 a 79).</li>
    <li><b>CoBank (3/12/2026):</b> espera até 1 milhão de acres a mais de soja em 2027, com espaço para a soja safrinha depois do trigo de inverno.</li>
    <li><b>Curva da CBOT:</b> a relação cai de 2,88 nos contratos de março/2027 para 2,56 na safra nova e 2,47 a 2,51 nos contratos de 2028.</li>
  </ul>

  {chart('Relação soja/milho por vencimento', 'Fechamento de 18/12/2026; mesmo mês de entrega (X/Z = soja novembro ÷ milho dezembro); linha tracejada em 2,5', G.g_curva(), FCME, [('Safra nova 2027', '#1E4812'), ('Demais contratos de 2027', '#7FA968'), ('Contratos de 2028', '#C9D9BE')])}

  <p class="abp-p">A curva descendente é a informação mais importante do estudo: o mercado já embute que a relação de hoje não se sustenta. Quem negocia safra nova não está pagando 2,88; está pagando 2,56, e 2,47 para 2028.</p>

  <h2 class="abp-h2" id="brasil">E no Brasil? A relação nas praças e na safra 2026/27</h2>
  <p class="abp-p">No físico brasileiro, a relação tem nível próprio em cada praça, porque o milho tem frete e mercado interno diferentes da soja. Em Mato Grosso, longe dos consumidores de milho, a relação normal é mais alta; no Sul, mais baixa. Por isso a comparação certa é de cada praça com o seu próprio histórico.</p>

  <table class="abp-table">
    <thead><tr><th>Praça</th><th>Soja (R$/sc)</th><th>Milho (R$/sc)</th><th>Relação</th><th>Mediana 2020-26</th><th>Percentil</th></tr></thead>
    <tbody>
      <tr><td>Sorriso (MT)</td><td>138,00</td><td>43,00</td><td>3,21</td><td>2,53</td><td>88</td></tr>
      <tr><td>Rondonópolis (MT)</td><td>145,00</td><td>47,50</td><td>3,05</td><td>2,36</td><td>94</td></tr>
      <tr><td>Maringá (PR)</td><td>161,00</td><td>60,00</td><td>2,68</td><td>2,13</td><td>96</td></tr>
      <tr><td>Passo Fundo (RS)</td><td>163,00</td><td>67,00</td><td>2,43</td><td>2,00</td><td>98</td></tr>
    </tbody>
  </table>
  <p class="abp-p" style="font-size:13px;color:#7a7a7a;">Preços físicos de 10/12/2026. Percentil: parcela dos dias desde janeiro de 2020 com relação abaixo da atual. Fonte: planilha de preços físicos AgroBasis.</p>

  <p class="abp-p">O sinal é o mesmo de Chicago: em todas as praças, a soja está entre as leituras mais altas da série frente ao milho. Três implicações práticas:</p>
  <ul class="abp-list">
    <li><b>Milho de verão:</b> a Conab projeta a área de milho primeira safra em 4,50 milhões de hectares em 2026/27, alta de 9,7%, contra 1,4% da soja (49,3 milhões de hectares). No Rio Grande do Sul, o milho de verão cresceu 11,8%. Essa área foi decidida no meio de 2026, quando a relação em Passo Fundo estava perto da mediana (2,14 entre junho e setembro). Se a relação atual se mantiver até a próxima decisão, o sinal para 2027/28 vira a favor da soja.</li>
    <li><b>Milho safrinha:</b> não disputa área com a soja, porque vem depois dela. A relação pesa no pacote tecnológico e na disposição de investir, não na área. A Conab projeta 18,5 milhões de hectares (+3,7%).</li>
    <li><b>Quem compra milho:</b> para suinocultura, avicultura e etanol de milho, relação alta significa milho barato frente à soja e ao farelo. É o momento em que o custo da ração fica mais favorável em relação à proteína.</li>
  </ul>

  <h2 class="abp-h2" id="tese">A tese e os cenários para 2027</h2>
  <p class="abp-p">Juntando as peças: a relação soja/milho em 2,88 está sustentada por fluxo (compras chinesas antecipadas nos EUA e posição dos fundos), enquanto os estoques apontam para algo entre 2,34 e 2,52. O próprio mercado futuro precifica a volta (2,56 na safra nova, 2,47 em 2028), e o mecanismo de correção, a troca de área nos EUA, já está em andamento nos orçamentos para 2027. Historicamente, o ajuste acima de 2,8 veio mais pela soja do que pelo milho.</p>

  <table class="abp-table">
    <thead><tr><th>Cenário</th><th>O que precisa acontecer</th><th>Relação</th></tr></thead>
    <tbody>
      <tr><td><b>Base: correção gradual</b></td><td>Mais soja e menos milho no relatório de intenção de plantio do USDA (fim de março de 2027); safra sul-americana normal; China mantém o ritmo sem acelerar</td><td>2,45 a 2,65 até o plantio americano</td></tr>
      <tr><td><b>Correção rápida pela soja</b></td><td>China desacelera compras (a importação chinesa de novembro, 6,1 milhões de toneladas, foi a menor para o mês desde 2018) e o Brasil colhe os 181,6 milhões de toneladas da Conab</td><td>Abaixo de 2,45</td></tr>
      <tr><td><b>Relação segue alta</b></td><td>Quebra relevante de soja na América do Sul (Matopiba sob El Niño forte) ou demanda chinesa nos EUA além do acordo</td><td>Acima de 2,8 por mais tempo</td></tr>
      <tr><td><b>Correção pelo milho</b></td><td>Área de milho nos EUA cai mais que o esperado, problema na safrinha brasileira ou fundos zeram a posição vendida</td><td>Queda da relação com alta do milho</td></tr>
    </tbody>
  </table>

  <p class="abp-p">O que invalidaria a tese: estoque de soja americano caindo para perto de 2013/14 (menos de 4% do uso) ou uma quebra de oferta que torne a soja escassa de fato, e não só disputada. Hoje, nenhum dos dois aparece nos números.</p>

  <div class="abp-note"><b>Como usar este estudo:</b> a relação não diz se a soja ou o milho vão subir ou cair em reais; isso depende também do dólar e do prêmio. Ela diz qual dos dois está relativamente caro. Com a relação no percentil 98, a pergunta útil para quem tem soja e milho para negociar é se as decisões de venda e de proteção estão considerando essa assimetria. Com essas premissas, faz sentido acompanhar de perto a relação de safra nova até o relatório de intenção de plantio do USDA, no fim de março de 2027.</div>

  {cta('Relação entre culturas: soja, milho e trigo', 'O painel mostra a relação de hoje contra os últimos 15 anos, a safra nova contra a mesma data dos anos anteriores e a curva por vencimento.', '/dashboards/relacao-entre-culturas/')}

  <h2 class="abp-h2" id="faq">Perguntas frequentes</h2>
''' + '\n'.join(f'''  <details class="abp-faq-item">
    <summary>{q} <i data-lucide="chevron-down"></i></summary>
    <p class="abp-faq-a">{a}</p>
  </details>''' for q, a in FAQ) + f'''

  <p class="abp-p" style="margin-top:26px;">Leia também: <a href="/analises/termometro-de-venda-soja-milho/" style="color:#1E4812;font-weight:600;">o Termômetro de Venda da soja e do milho</a>, e acompanhe a <a href="/dashboards/posicao-fundos-cftc/" style="color:#1E4812;font-weight:600;">posição dos fundos em Chicago</a> e os balanços do <a href="/dashboards/usda-milho/" style="color:#1E4812;font-weight:600;">USDA para o milho</a> e para a <a href="/dashboards/usda-complexo-soja/" style="color:#1E4812;font-weight:600;">soja</a>.</p>

  <div class="abp-sources">
    <b>Fontes consultadas para este artigo:</b> CME Group (CBOT), fechamentos diários de soja e milho de jan/2011 a 18/12/2026 via TradingView; USDA WASDE e PSD Online (dezembro/2026); USDA NASS, Crop Production (10/11/2026); USDA FAS, Export Sales; CFTC, Commitments of Traders (16/12/2026); Conab, 3º levantamento da safra 2026/27 (dezembro/2026); Administração Geral de Alfândegas da China; farmdoc daily, Universidade de Illinois, "Update on Relative Corn and Soybean Returns for 2027" (8/12/2026); CoBank via Brownfield Ag News (3/12/2026); Universidade Purdue via Farm Progress; planilha de preços físicos AgroBasis.
  </div>

  <div class="abp-author-box">
    <div class="abp-author-icon"><i data-lucide="pen-line"></i></div>
    <div class="abp-author-text"><b>Lucas Jesse</b> · CNPI-P | CFP | Ancord Agro 100<br>AgroBasis: inteligência de mercado para o agronegócio, com dashboards, análises e conteúdo educacional baseados em dados oficiais.</div>
  </div>

  <div class="abp-disclaimer">
    Fonte dos dados: CME Group, USDA, Conab, CFTC e AgroBasis. Estatísticas históricas não garantem resultados futuros. Conteúdo referencial para acompanhamento de mercado, elaborado pela equipe AgroBasis. Não constitui recomendação de investimento, compra ou venda.
  </div>

</div>
</div>

<script>
  if (window.lucide) {{ lucide.createIcons(); }} else {{ window.addEventListener('load', () => lucide.createIcons()); }}
</script>
'''

schema_art = {"@context": "https://schema.org", "@type": "Article", "headline": TITULO, "description": DESC,
              "author": {"@type": "Person", "name": "Lucas Jesse"}, "publisher": {"@type": "Organization", "name": "AgroBasis"},
              "datePublished": DATA, "dateModified": DATA, "mainEntityOfPage": URL}
schema_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Início", "item": "https://agrobasis.com.br/"},
    {"@type": "ListItem", "position": 2, "name": "Análises", "item": "https://agrobasis.com.br/analises/"},
    {"@type": "ListItem", "position": 3, "name": "Relação soja/milho", "item": URL}]}
schema_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}

topo = f'''<!--
============================================================
AGROBASIS · ESTUDO: RELAÇÃO SOJA/MILHO E A SAFRA 2027
============================================================
URL: /analises/{SLUG}/

CONFIGURAÇÃO NO PLUGIN DE SEO:
  Title (SEO): {SEO_T}
  Meta description: {DESC}
  Slug: {SLUG}
  Frase-chave de foco: relação soja milho

NOTA DE DADOS (conferidos em 21/12/2026):
  Preços CBOT: dados/interculturas.json (CME via TradingView), fechamento de 18/12/2026. Contínuo 1! de soja e milho desde 31/01/2011;
    safra nova = ZSX/ZCZ de cada ano; curva por vencimento do mesmo arquivo. Percentis, médias, episódios acima de 2,8 e
    retornos de 126 pregões calculados pela AgroBasis sobre essa série.
  Estoque/uso e área colhida: USDA PSD (dados/usda/soja.json e milho.json, WASDE de 10/12/2026). EUA: estoque final ÷ (consumo + exportação);
    mundo: estoque final ÷ consumo. Modelos: regressão linear da relação média do ano-safra (set-ago) sobre a razão dos estoques, 2011/12 a 2025/26.
  Área plantada EUA 2025 e 2026: USDA NASS Crop Production, 10/11/2026.
  Brasil: Conab 3º levantamento 2026/27; preços físicos por praça de 10/12/2026 (dados/basis/soja.json e milho.json).
  Compras chinesas, vendas dos EUA, fundos, importação chinesa: mesmos números conferidos no roteiro do vídeo de 18/12/2026.
  farmdoc daily 8/12/2026; Brownfield/CoBank 3/12/2026; Farm Progress/Purdue (média 2,42 desde 2007).

NOTA DE ESTILO: sem travessão, tom sóbrio e direto.
NOTA DE DESIGN: Design System AgroBasis, Geist + Sora, Lucide, gráficos em SVG puro.
============================================================
-->

'''

html = (topo + CSS + '\n' + corpo +
        '\n<script type="application/ld+json">\n' + json.dumps(schema_art, ensure_ascii=False, indent=2) + '\n</script>\n' +
        '<script type="application/ld+json">\n' + json.dumps(schema_bc, ensure_ascii=False, indent=2) + '\n</script>\n' +
        '<script type="application/ld+json">\n' + json.dumps(schema_faq, ensure_ascii=False, indent=2) + '\n</script>\n')
open('/home/claude/estudo/relacao-soja-milho.html', 'w').write(html)
json.dump({'titulo': TITULO, 'seo_t': SEO_T, 'desc': DESC, 'slug': SLUG}, open('/home/claude/estudo/meta.json', 'w'), ensure_ascii=False)
print(len(html))
