# Monta o HTML final do artigo do WASDE de dezembro de 2026
import json
G = json.load(open('/home/claude/wasde/graficos.json'))
CSS = open('/home/claude/wasde/css_head.html').read()
REACAO = open('/home/claude/wasde/reacao.html').read()

def chart(tit, sub, g, fonte, legenda=None):
    leg = ''
    if legenda:
        leg = '<div class="abp-legend">' + ''.join(
            f'<span class="abp-legend-item"><span class="abp-legend-dot" style="background:{c};{extra}"></span> {t}</span>'
            for t, c, extra in legenda) + '</div>'
    return (f'<div class="abp-chart-card">\n<div class="abp-chart-title">{tit}</div>\n<div class="abp-chart-sub">{sub}</div>\n'
            f'{leg}{g}\n<div class="abp-chart-caption">{fonte}</div>\n</div>')

def cta(h, p, url, botao='Acessar o dashboard'):
    return (f'<div class="abp-cta-box">\n<h3>{h}</h3>\n<p>{p}</p>\n'
            f'<a href="{url}" class="abp-cta-btn">{botao} <i data-lucide="arrow-right"></i></a>\n</div>')

FONTE = 'Fonte: USDA PSD (dezembro/2026) · Elaboração: AgroBasis'
TITULO = 'Relatório USDA de dezembro de 2026: EUA exportam menos milho, mas o mundo segue apertado'
DESC = 'WASDE de dezembro/2026: USDA corta 100 milhões de bushels da exportação de milho dos EUA e eleva o estoque. Soja neutra, trigo com mais oferta. Os impactos no Brasil.'

FAQ = [
    ('O que mudou no relatório do USDA de dezembro de 2026?',
     'O USDA cortou a exportação de milho dos EUA em 100 milhões de bushels, para 3,175 bilhões (80,6 milhões de toneladas), e elevou o estoque final americano de 44,7 para 47,2 milhões de toneladas. Na soja, subiu a exportação em 20 milhões de bushels e cortou o esmagamento no mesmo volume. No trigo, a produção mundial subiu 1,7 milhão de toneladas.'),
    ('O relatório foi baixista para o milho?',
     'Para o balanço americano, sim: o estoque final de 1,858 bilhão de bushels ficou 73 milhões acima da média esperada pelo mercado (1,785 bilhão). No mundo, porém, o estoque de 281,4 milhões de toneladas veio 1 milhão abaixo do esperado, e o estoque sobre consumo, de 21,6%, segue no menor nível desde 2012/13.'),
    ('O USDA mudou a safra do Brasil?',
     'Não. O USDA manteve o Brasil com 186 milhões de toneladas de soja e 141 milhões de milho, com exportação de 118 e 43 milhões de toneladas. No trigo, cortou a produção brasileira de 5,8 para 5,0 milhões de toneladas e elevou a importação para 8,0 milhões.'),
    ('Por que o USDA reduziu a exportação de milho americano?',
     'Porque as inspeções de exportação de novembro não acompanharam o ritmo do ano anterior. Mesmo com o corte, a projeção de 80,6 milhões de toneladas é a segunda maior da série, atrás apenas do recorde de 87,1 milhões de 2025/26.'),
    ('Quando sai o próximo WASDE?',
     'Em 12 de janeiro de 2027, junto com a estimativa final da safra americana de 2026 e os estoques trimestrais do USDA. Costuma ser o relatório de inverno com maior impacto sobre o milho.'),
]

corpo = f'''
<div class="abp-article">
<div class="abp-narrow">

  <div class="abp-breadcrumb">
    <a href="/">Início</a> &nbsp;›&nbsp;
    <a href="/analises/">Análises</a> &nbsp;›&nbsp;
    USDA de dezembro de 2026
  </div>

  <div class="abp-badge"><i data-lucide="bar-chart-3"></i> WASDE · Milho, Soja e Trigo</div>
  <h1 class="abp-h1">{TITULO}</h1>
  <p class="abp-lead">O USDA cortou a exportação de milho dos Estados Unidos e elevou o estoque americano acima do que o mercado esperava. No mundo, a produção de milho também caiu e o estoque global ficou abaixo das estimativas. Soja sem surpresas, trigo com mais oferta. Veja os números, os gráficos e o que muda para o Brasil.</p>
  <div class="abp-meta">Por Lucas Jesse · Publicado em 10 de dezembro de 2026 · Leitura de 9 min</div>

  <div class="abp-toc">
    <div class="abp-toc-title">Neste artigo</div>
    <ol>
      <li><a href="#resumo">O relatório em 7 números</a></li>
      <li><a href="#milho-eua">Milho nos EUA: exportação menor, estoque maior</a></li>
      <li><a href="#milho-mundo">Milho no mundo: produção cai e o balanço segue justo</a></li>
      <li><a href="#soja">Soja: um relatório neutro</a></li>
      <li><a href="#trigo">Trigo: mais oferta no mundo, menos no Brasil</a></li>
      <li><a href="#reacao">A reação de Chicago</a></li>
      <li><a href="#brasil">O que muda para o Brasil</a></li>
      <li><a href="#faq">Perguntas frequentes</a></li>
    </ol>
  </div>

  <h2 class="abp-h2" id="resumo">O relatório em 7 números</h2>
  <p class="abp-p">O USDA publicou nesta quinta-feira, 10 de dezembro de 2026, às 14h de Brasília, o relatório mensal de oferta e demanda (WASDE). Dezembro costuma ser um relatório de demanda: a produção americana fica como estava em novembro e as revisões aparecem na exportação, no consumo e nos números dos outros países. Foi o que aconteceu.</p>
  <table class="abp-table">
    <thead><tr><th>Safra 2026/27 (mi t)</th><th>Novembro</th><th>Dezembro</th><th>Mercado esperava</th></tr></thead>
    <tbody>
      <tr><td>Milho EUA: exportação</td><td>83,2</td><td><b>80,6</b></td><td>corte menor</td></tr>
      <tr><td>Milho EUA: estoque final</td><td>44,7</td><td><b>47,2</b></td><td>45,3</td></tr>
      <tr><td>Milho mundo: estoque final</td><td>281,9</td><td><b>281,4</b></td><td>282,4</td></tr>
      <tr><td>Soja EUA: estoque final</td><td>8,16</td><td><b>8,17</b></td><td>8,11</td></tr>
      <tr><td>Soja mundo: estoque final</td><td>123,5</td><td><b>124,1</b></td><td>123,7</td></tr>
      <tr><td>Trigo EUA: estoque final</td><td>20,2</td><td><b>20,4</b></td><td>20,3</td></tr>
      <tr><td>Trigo mundo: estoque final</td><td>280,8</td><td><b>282,9</b></td><td>281,5</td></tr>
    </tbody>
  </table>
  <p class="abp-p">A leitura geral: <b>baixista para o milho americano</b>, neutra para a soja e levemente baixista para o trigo no mundo. O detalhe que muda a interpretação está no milho: os EUA vão vender menos, mas o mundo também vai produzir menos, e o estoque global ficou abaixo do esperado.</p>

  <h2 class="abp-h2" id="milho-eua">Milho nos EUA: exportação menor, estoque maior</h2>
  <p class="abp-p">A principal mudança do relatório foi o corte de <b>100 milhões de bushels</b> na exportação de milho americano, que passou para 3,175 bilhões de bushels, ou <b>80,6 milhões de toneladas</b>. Segundo o USDA, as inspeções de exportação de novembro não acompanharam o ritmo do ano anterior. O mercado esperava um ajuste menor, de cerca de 27 milhões de bushels.</p>
  <p class="abp-p">É preciso colocar o número em perspectiva. Mesmo com o corte, a exportação projetada é a segunda maior da história, atrás apenas do recorde de 87,1 milhões de toneladas de 2025/26. O que mudou foi o ritmo: depois de um ano excepcional, o milho americano volta a dividir o mercado com Brasil e Argentina.</p>
  {chart('Milho: exportação dos EUA', 'Milhões de toneladas por safra · 2026/27 com o corte de dezembro', G['g2'], FONTE)}
  <p class="abp-p">Com a produção mantida em 403,7 milhões de toneladas, todo o milho que deixa de ser exportado vai para o estoque. O estoque final subiu de 1,758 para <b>1,858 bilhão de bushels</b> (de 44,7 para 47,2 milhões de toneladas), 73 milhões de bushels acima da média das estimativas e perto do topo do intervalo pesquisado (1,710 a 1,883 bilhão).</p>
  <p class="abp-p">Na relação estoque sobre uso, o indicador que o mercado precifica, o milho americano passa de 10,8% para <b>11,5%</b>, acima da média dos 5 anos anteriores (10,8%). O relatório de novembro tinha deixado o balanço justo, com o corte de produtividade. O de dezembro devolve parte dessa folga.</p>
  {chart('Milho nos EUA: estoque final sobre o uso', '% · estoque final dividido por consumo doméstico mais exportação, safras 2014/15 a 2026/27', G['g1'], FONTE,
         [('Safra 2026/27', '#1E4812', 'height:10px;'), ('Média dos 5 anos anteriores: 10,8%', '#A17149', '')])}
  <p class="abp-p">O USDA manteve o preço médio projetado ao produtor americano em <b>US$ 4,60 por bushel</b> no milho e US$ 12,10 na soja.</p>

  {cta('Oferta e demanda de milho de todos os países', 'Produção, consumo, exportação e estoques, atualizados automaticamente a cada relatório do USDA.', '/dashboards/usda-milho/')}

  <h2 class="abp-h2" id="milho-mundo">Milho no mundo: produção cai e o balanço segue justo</h2>
  <p class="abp-p">Fora dos EUA, o relatório foi na direção oposta. O USDA cortou a produção mundial de milho em <b>9,5 milhões de toneladas</b>, para 1.282,1 milhões. O maior corte veio da Índia, seguida por Etiópia, Ucrânia e União Europeia.</p>
  {chart('Milho: revisão da produção 2026/27 por país', 'Milhões de toneladas · diferença entre o relatório de dezembro e o de novembro', G['g3'], FONTE)}
  <p class="abp-p">O consumo mundial também caiu, 5,9 milhões de toneladas, para 1.304,1 milhões. Como a produção caiu mais que o consumo, o estoque mundial recuou para <b>281,4 milhões de toneladas</b>, cerca de 1 milhão abaixo do que o mercado esperava. A relação entre estoque e consumo fica em 21,6%, o menor nível desde a safra 2012/13.</p>
  <p class="abp-p">O número que mais interessa a quem exporta é o estoque fora da China. A China detém 167 milhões de toneladas, 59% do estoque mundial, e esse milho não chega ao mercado internacional. Fora dela, a relação estoque sobre consumo cai de 13,4% em 2025/26 para <b>11,6%</b> em 2026/27.</p>
  {chart('Milho: estoque final sobre o consumo', '% · mundo e mundo sem a China, safras 2012/13 a 2026/27', G['g4'], FONTE,
         [('Mundo', '#1E4812', ''), ('Mundo sem a China', '#A17149', '')])}
  <h3 class="abp-h3">O comércio mundial encolhe</h3>
  <p class="abp-p">O comércio mundial de milho foi reduzido em 4,6 milhões de toneladas, para 204,8 milhões. Além dos EUA, a Ucrânia perdeu 1,0 milhão de toneladas de exportação, e a China deve importar 1,0 milhão a menos, apenas 4,0 milhões de toneladas. Brasil (43 milhões) e Argentina (40 milhões) foram mantidos.</p>
  {chart('Milho: exportação dos principais países', 'Milhões de toneladas · safras 2024/25 a 2026/27', G['g5'], FONTE,
         [('EUA', '#2F6FB5', 'height:10px;'), ('Brasil', '#1E4812', 'height:10px;'), ('Argentina', '#A17149', 'height:10px;'), ('Ucrânia', '#9C8A1E', 'height:10px;')])}
  <p class="abp-p">Somando os quatro grandes exportadores, a relação estoque sobre uso fica em 11,0%, acima dos 10,6% de novembro, mas abaixo dos 11,8% de 2025/26. Em resumo: há mais milho parado nos EUA, mas o mundo continua consumindo mais do que produz, pela quarta vez em sete safras.</p>

  <h2 class="abp-h2" id="soja">Soja: um relatório neutro</h2>
  <p class="abp-p">Na soja, o USDA elevou a exportação americana em 20 milhões de bushels, para 1,74 bilhão (<b>47,4 milhões de toneladas</b>), e cortou o esmagamento no mesmo volume. O estoque final ficou praticamente igual, em 300 milhões de bushels (8,17 milhões de toneladas), em linha com a expectativa de 298 milhões.</p>
  <p class="abp-p">A América do Sul também ficou como estava: o Brasil segue com <b>186 milhões de toneladas</b> e exportação de 118 milhões, e a Argentina com 50 milhões. O estoque mundial subiu 0,6 milhão de toneladas, para 124,1 milhões, e a China continua com importação projetada de 115 milhões de toneladas.</p>
  {chart('Soja: exportação do Brasil e dos EUA', 'Milhões de toneladas · safras 2016/17 a 2026/27', G['g6'], FONTE,
         [('Brasil', '#1E4812', ''), ('EUA', '#2F6FB5', '')])}
  <p class="abp-p">O gráfico resume por que o relatório americano perdeu peso para a soja nesta época do ano. O Brasil deve responder por 61% da exportação mundial de 193,1 milhões de toneladas. A partir de agora, o que mexe no preço é a confirmação da safra brasileira e o ritmo de compras da China, não o balanço dos EUA.</p>

  {cta('Complexo soja: grão, farelo e óleo', 'O balanço de oferta e demanda de cada país, com o histórico de todas as safras desde 2000.', '/dashboards/usda-complexo-soja/')}

  <h2 class="abp-h2" id="trigo">Trigo: mais oferta no mundo, menos no Brasil</h2>
  <p class="abp-p">A produção mundial de trigo subiu 1,7 milhão de toneladas, para 829,2 milhões, com aumentos na Índia, na União Europeia, no Canadá e na Argentina. O estoque mundial foi para <b>282,9 milhões de toneladas</b>, acima dos 281,5 milhões esperados. O balanço americano praticamente não mudou.</p>
  <p class="abp-p">Para o Brasil, o relatório traz duas notícias. A primeira é a safra brasileira, que o USDA cortou de 5,8 para <b>5,0 milhões de toneladas</b>, com importação elevada para 8,0 milhões, a maior da série recente. A segunda é a Argentina, que teve a produção elevada para 24,0 milhões de toneladas e deve exportar 17,5 milhões. Ou seja, o Brasil vai importar mais, e o fornecedor mais próximo tem trigo de sobra.</p>
  {chart('Trigo no Brasil: produção e importação', 'Milhões de toneladas por ano-safra, segundo o USDA', G['g7'], FONTE,
         [('Produção', '#1E4812', 'height:10px;'), ('Importação', '#A17149', 'height:10px;')])}

  {REACAO}

  <h2 class="abp-h2" id="brasil">O que muda para o Brasil</h2>
  <h3 class="abp-h3">Milho: Chicago perde suporte, mas a B3 depende de outros fatores</h3>
  <p class="abp-p">Para o milho em Chicago, o relatório tira parte do suporte construído em novembro. Um estoque americano de 47 milhões de toneladas e uma relação estoque sobre uso de 11,5% não sustentam, sozinhos, uma alta prolongada.</p>
  <p class="abp-p">O efeito na B3 tende a ser menor. O preço do milho brasileiro depende mais do dólar, do prêmio de exportação nos portos e da expectativa para a safrinha do que de 100 milhões de bushels nos EUA. O ponto de atenção está no segundo semestre de 2027: com mais milho americano disponível e comércio mundial menor, a janela de exportação da safrinha pode ter mais concorrência.</p>
  <p class="abp-p">Por outro lado, o balanço mundial sem a China continua justo, e a Argentina deve produzir 57 milhões de toneladas, contra 64 milhões em 2025/26. Uma quebra na América do Sul teria efeito maior em um mundo com pouca folga.</p>
  <h3 class="abp-h3">Soja: o foco passa para a safra brasileira</h3>
  <p class="abp-p">Sem mudança nos números, a soja volta a depender do clima no Brasil e na Argentina entre dezembro e fevereiro e do ritmo de compras da China. Com 186 milhões de toneladas no preço, o risco para o produtor brasileiro está mais no basis da colheita do que em Chicago.</p>
  <h3 class="abp-h3">Trigo: a paridade de importação manda</h3>
  <p class="abp-p">Com produção menor e importação de 8 milhões de toneladas, o preço interno do trigo passa a seguir a paridade de importação. Uma Argentina com 24 milhões de toneladas e estoque mundial maior pesam sobre essa paridade no início da entressafra.</p>

  <div class="abp-pullquote">Em resumo: os EUA têm mais milho do que se imaginava, o mundo continua com pouco. Para o Brasil, o que decide 2027 é o clima na América do Sul e o dólar, não o estoque americano.</div>

  <h3 class="abp-h3">O que acompanhar até janeiro</h3>
  <ul class="abp-list">
    <li><b>Vendas semanais de exportação dos EUA:</b> toda quinta-feira. Se o ritmo do milho melhorar, o corte de dezembro pode ser revertido.</li>
    <li><b>Clima no Sul do Brasil e na Argentina:</b> o período crítico da soja e do milho de verão vai até fevereiro.</li>
    <li><b>Posição dos fundos:</b> o relatório da CFTC, toda sexta-feira, mostra se o mercado está montando ou desmontando apostas.</li>
    <li><b>WASDE de 12 de janeiro:</b> traz a safra final dos EUA e os estoques trimestrais, e costuma mexer mais no milho do que o de dezembro.</li>
  </ul>

  {cta('Vendas de exportação dos EUA, toda semana', 'Vendas e embarques de milho, soja e trigo por destino, contra o ritmo necessário para bater a projeção do USDA.', '/dashboards/exportacoes-eua-usda/')}

  <p class="abp-p">Para comparar com o mês anterior, veja a <a href="/analises/usda-novembro-2026-wasde-soja-milho/" style="color:#1E4812;font-weight:600;">análise do relatório USDA de novembro de 2026</a>. O balanço de trigo de todos os países está no <a href="/dashboards/usda-trigo/" style="color:#1E4812;font-weight:600;">dashboard USDA Trigo</a>.</p>

  <h2 class="abp-h2" id="faq">Perguntas frequentes</h2>
''' + ''.join(f'''  <details class="abp-faq-item">
    <summary>{q} <i data-lucide="chevron-down"></i></summary>
    <p class="abp-faq-a">{a}</p>
  </details>
''' for q, a in FAQ) + '''
  <div class="abp-sources">
    <b>Fontes consultadas para este artigo:</b> USDA WASDE (10/12/2026 e 10/11/2026); USDA PSD Online (dados dos dashboards AgroBasis); expectativas de mercado: pesquisa Dow Jones via DTN; CME Group/CBOT; RFD-TV; Farm Progress; ADM Investor Services.
  </div>

  <div class="abp-author-box">
    <div class="abp-author-icon"><i data-lucide="pen-line"></i></div>
    <div class="abp-author-text"><b>Lucas Jesse · CNPI-P | CFP® | Ancord Agro 100</b><br>Analista de commodities agrícolas e fundador do AgroBasis.</div>
  </div>

  <div class="abp-disclaimer">
    Fonte dos dados: USDA e CME Group. Conteúdo referencial para acompanhamento de mercado. Não constitui recomendação de investimento, compra ou venda.
  </div>

</div>
</div>

<script>
  if (window.lucide) { lucide.createIcons(); } else { window.addEventListener('load', () => lucide.createIcons()); }
</script>
'''

ld_art = {"@context": "https://schema.org", "@type": "Article", "headline": TITULO, "description": DESC,
          "author": {"@type": "Person", "name": "Lucas Jesse"}, "publisher": {"@type": "Organization", "name": "AgroBasis"},
          "datePublished": "2026-12-10", "dateModified": "2026-12-10",
          "mainEntityOfPage": "https://agrobasis.com.br/analises/usda-dezembro-2026-wasde-milho-soja-trigo/"}
ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}

cab = '''<!--
============================================================
AGROBASIS · ANÁLISE: RELATÓRIO USDA (WASDE) DE DEZEMBRO DE 2026
============================================================
URL: /analises/usda-dezembro-2026-wasde-milho-soja-trigo/

CONFIGURAÇÃO NO PLUGIN DE SEO:
  Title (SEO): USDA dezembro 2026: EUA exportam menos milho e estoque sobe | AgroBasis
  Meta description: ''' + DESC + '''
  Slug: usda-dezembro-2026-wasde-milho-soja-trigo
  Frase-chave de foco: relatório USDA dezembro 2026

NOTA DE DADOS (conferidos em 10/12/2026):
  Balanços por país: USDA PSD de dezembro e novembro de 2026 (dados/usda/*.json, os mesmos dos dashboards).
  Estoque sobre uso EUA = estoque final / (consumo doméstico + exportação). Mundo sem China = (estoque mundo - China) / (consumo mundo - China).
  Exportadores de milho = EUA, Brasil, Argentina e Ucrânia.
  Exportação de milho 3,175 bi bu, estoque 1,858 bi bu, preço médio US$ 4,60 e 12,10: USDA via RFD-TV, Farm Progress, TipRanks.
  Expectativas: pesquisa Dow Jones (DTN, 08/12/2026). Conversões: milho 1 bu = 25,4012 kg; soja 27,2155 kg; trigo 27,2155 kg.
============================================================
-->

'''
html = (cab + CSS + '\n' + corpo + '\n<script type="application/ld+json">\n' + json.dumps(ld_art, ensure_ascii=False) +
        '\n</script>\n<script type="application/ld+json">\n' + json.dumps(ld_faq, ensure_ascii=False) + '\n</script>\n')
assert '—' not in html, 'travessão encontrado'
open('/home/claude/wasde/usda-dezembro-2026-wasde-milho-soja-trigo.html', 'w').write(html)
print(len(html))
