"""Monta a página "Copom e Juros Futuros" (juros.html): CSS base da Curva do Dólar + extras + corpo + FAQ."""
import json
from pathlib import Path

base = Path("dolar.html").read_text().split("\n")
ini = next(i for i, l in enumerate(base) if l.startswith("<link"))
fim = next(i for i, l in enumerate(base) if l.startswith("</style>"))
extra = """.abj-prox{display:flex;flex-direction:column;align-items:flex-end;gap:2px;text-align:right}
.abj-prox b{font-family:Sora,sans-serif;font-size:30px;font-weight:700;line-height:1.05;color:var(--vd)}
.abj-pl{font-size:12.5px;color:var(--mt)}
.abj-tw{max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch;margin-bottom:6px}
.abj-t{width:100%;border-collapse:collapse;font-size:13.5px;white-space:nowrap}
.abj-t th,.abj-t td{padding:9px 10px;border-bottom:1px solid var(--ln);text-align:right}
.abj-t th:first-child,.abj-t td:first-child{text-align:left}
.abj-t thead th{font-size:11.5px;color:var(--mt);font-weight:600;text-transform:uppercase;letter-spacing:.05em}
.abj-t td b{font-weight:700}
.abj-t .abj-cen{text-align:left;color:var(--tx);font-size:13px}
.abj-t tr.abj-prox1 td{background:#F3F7EE}
.abj-fx{color:var(--tx);font-weight:600}.abj-mt{color:var(--mt)}
.abj-f td small{display:inline-block;margin-left:6px;font-size:11.5px}
.abj-row{grid-template-columns:1fr 1fr}
@media (max-width:900px){.abj-row{grid-template-columns:1fr}}
@media (max-width:560px){.abj-prox{align-items:flex-start;text-align:left}.abj-prox b{font-size:24px}.abj-t{font-size:12.5px}.abj-t th,.abj-t td{padding:8px 6px}
  #jTab th:nth-child(2),#jTab td:nth-child(2),#jTab th:nth-child(7),#jTab td:nth-child(7){display:none}}"""
css = "\n".join(base[ini:fim]) + "\n" + extra + "\n</style>"
faq = [
    ("Como o painel calcula a Selic implícita?",
     "A partir das taxas dos contratos de DI futuro da B3. Cada contrato embute o CDI médio esperado até o seu vencimento. "
     "O painel supõe que o CDI só muda nas datas do Copom e encontra, reunião a reunião, o nível de Selic que reproduz as taxas de todos os vencimentos. "
     "É o mesmo método usado pelas mesas de juros, com o calendário de dias úteis da ANBIMA."),
    ("O que significam os cenários e as porcentagens?",
     "Mostram como a variação precificada se divide entre os dois movimentos de 0,25 ponto mais próximos. "
     "Se o DI embute uma queda de 0,10 ponto, isso equivale a 40% de chance de corte de 0,25 e 60% de manutenção. É uma leitura do preço, não uma pesquisa de opinião."),
    ("Por que o mercado e o Focus podem divergir?",
     "O Focus é a mediana das projeções de economistas. O DI futuro é preço: reflete onde o dinheiro está apostado e inclui um prêmio de risco, "
     "que cresce nos vencimentos mais longos. Quando o mercado está acima do Focus, os investidores exigem juro mais alto do que os economistas projetam, o que costuma indicar desconfiança com inflação ou contas públicas."),
    ("O que é o juro real de 12 meses?",
     "É a taxa do DI para um ano descontada da inflação esperada para os próximos 12 meses, segundo o Focus. Indica quanto o juro rende acima da inflação, e por isso mede o quanto a política monetária está apertada."),
    ("De onde vêm os dados e quando são atualizados?",
     "DI futuro da B3 (com atraso de 10 a 15 minutos) e Selic, CDI e Boletim Focus do Banco Central. O painel é atualizado no meio e no fim de cada pregão, e às segundas-feiras logo após a publicação do Focus."),
]
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
    {"@type": "WebApplication", "name": "Copom e Juros Futuros · AgroBasis", "applicationCategory": "FinanceApplication", "operatingSystem": "Web",
     "url": "https://agrobasis.com.br/dashboards/copom-e-juros-futuros/",
     "description": "Selic implícita no DI futuro para cada reunião do Copom, probabilidades de corte ou alta, comparação com o Boletim Focus, curva de juros e projeções de IPCA, Selic, câmbio e PIB.",
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"}, "publisher": {"@type": "Organization", "name": "AgroBasis", "url": "https://agrobasis.com.br"}}]}
cab = ("<!-- AgroBasis · Copom e Juros Futuros · painel em HTML\n"
       "     Dados: dados/juros.json no GitHub, gerado por exporta_juros.py (DI1 da B3, Selic, CDI e Focus do Banco Central). -->\n")
corpo = Path("juros-corpo.html").read_text()
h = cab + css + "\n\n" + corpo.replace("__FAQ__", "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)).replace("__LD__", json.dumps(ld, ensure_ascii=False))
Path("juros.html").write_text(h)
print("ok", len(h), h.count("__"))
