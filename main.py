import csv
from pathlib import Path


ARQUIVO_DATASET = Path("data") / "hotel_bookings.csv"
PASTA_GRAFICOS = Path("graficos")


def converter_valor(valor):
    valor = valor.strip()

    if valor in ("", "NULL"):
        return None

    try:
        if "." in valor:
            return float(valor)
        return int(valor)
    except ValueError:
        return valor


def carregar_dados():
    with ARQUIVO_DATASET.open("r", encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        return [
            {campo: converter_valor(valor) for campo, valor in linha.items()}
            for linha in leitor
        ]


def contar_por_campo(dados, campo):
    contagem = {}

    for linha in dados:
        chave = linha.get(campo) or "Nao informado"
        contagem[chave] = contagem.get(chave, 0) + 1

    return contagem


def ordenar_contagem(contagem):
    return sorted(contagem.items(), key=lambda item: (-item[1], str(item[0])))


def formatar_inteiro(valor):
    return f"{valor:,}".replace(",", ".")


def formatar_decimal(valor):
    return f"{valor:.2f}".replace(".", ",")


def formatar_percentual(valor):
    return f"{valor * 100:.1f}%".replace(".", ",")


def mostrar_titulo(titulo):
    print()
    print(titulo)
    print("-" * len(titulo))


def resumo_dataset(dados):
    hoteis = {linha["hotel"] for linha in dados if linha.get("hotel")}
    paises = {linha["country"] for linha in dados if linha.get("country")}
    anos = sorted({linha["arrival_date_year"] for linha in dados if linha.get("arrival_date_year")})

    print()
    print("Trabalho 2 - Analise de reservas de hotel")
    print("Dataset: Hotel Booking Demand")
    print(f"Arquivo usado: {ARQUIVO_DATASET}")
    print(
        f"Foram carregadas {formatar_inteiro(len(dados))} reservas, "
        f"com {len(hoteis)} tipos de hotel, "
        f"{len(paises)} paises e dados dos anos {', '.join(map(str, anos))}."
    )


def agrupar_por_hotel(dados):
    mostrar_titulo("Reservas agrupadas por tipo de hotel")

    grupos = ordenar_contagem(contar_por_campo(dados, "hotel"))

    for posicao, (hotel, total) in enumerate(grupos, start=1):
        print(f"{posicao}. {hotel}: {formatar_inteiro(total)} reservas")

    print()

def listar_top_paises(dados):
    mostrar_titulo("Top 10 paises com mais reservas")

    paises = ordenar_contagem(contar_por_campo(dados, "country"))[:10]

    for posicao, (pais, total) in enumerate(paises, start=1):
        print(f"{posicao}. {pais}: {formatar_inteiro(total)} reservas")

    print()

def comparar_hoteis(dados):
    mostrar_titulo("Comparacao entre City Hotel e Resort Hotel")

    hoteis = {}

    for linha in dados:
        hotel = linha["hotel"]

        if hotel not in hoteis:
            hoteis[hotel] = {
                "total": 0,
                "cancelamentos": 0,
                "soma_diarias": 0,
                "soma_antecedencia": 0,
                "soma_pedidos_especiais": 0,
            }

        hoteis[hotel]["total"] += 1
        hoteis[hotel]["cancelamentos"] += int(linha.get("is_canceled") or 0)
        hoteis[hotel]["soma_diarias"] += float(linha.get("adr") or 0)
        hoteis[hotel]["soma_antecedencia"] += int(linha.get("lead_time") or 0)
        hoteis[hotel]["soma_pedidos_especiais"] += int(linha.get("total_of_special_requests") or 0)

    for hotel, dados_hotel in sorted(hoteis.items()):
        total = dados_hotel["total"]
        taxa_cancelamento = dados_hotel["cancelamentos"] / total
        diaria_media = dados_hotel["soma_diarias"] / total
        antecedencia_media = dados_hotel["soma_antecedencia"] / total
        media_pedidos = dados_hotel["soma_pedidos_especiais"] / total

        print()
        print(hotel)
        print(f"Reservas: {formatar_inteiro(total)}")
        print(f"Cancelamentos: {formatar_inteiro(dados_hotel['cancelamentos'])}")
        print(f"Taxa de cancelamento: {formatar_percentual(taxa_cancelamento)}")
        print(f"Diaria media: {formatar_decimal(diaria_media)}")
        print(f"Antecedencia media: {formatar_decimal(antecedencia_media)} dias")
        print(f"Media de pedidos especiais: {formatar_decimal(media_pedidos)}")

    print()

def analisar_paises_com_conjuntos(dados):
    mostrar_titulo("Analise de paises usando conjuntos")

    paises_city = {
        linha["country"]
        for linha in dados
        if linha.get("hotel") == "City Hotel" and linha.get("country")
    }
    paises_resort = {
        linha["country"]
        for linha in dados
        if linha.get("hotel") == "Resort Hotel" and linha.get("country")
    }

    uniao = paises_city | paises_resort
    interseccao = paises_city & paises_resort
    apenas_city = paises_city - paises_resort
    apenas_resort = paises_resort - paises_city

    print(f"Paises do City Hotel: {', '.join(sorted(paises_city))}")
    print(f"Paises do Resort Hotel: {', '.join(sorted(paises_resort))}")
    print()
    print(f"Uniao: {', '.join(sorted(uniao))}")
    print(f"Interseccao: {', '.join(sorted(interseccao))}")
    print(f"Apenas City Hotel: {', '.join(sorted(apenas_city)) or 'nenhum'}")
    print(f"Apenas Resort Hotel: {', '.join(sorted(apenas_resort)) or 'nenhum'}")

    print()
    

def salvar_svg(nome_arquivo, conteudo):
    PASTA_GRAFICOS.mkdir(exist_ok=True)
    caminho = PASTA_GRAFICOS / nome_arquivo
    caminho.write_text(conteudo, encoding="utf-8")
    return caminho


def gerar_grafico_top_paises(dados):
    mostrar_titulo("Gerando grafico de top paises")

    paises = ordenar_contagem(contar_por_campo(dados, "country"))[:10]
    maior_valor = max(total for _, total in paises)

    largura = 900
    altura = 520
    inicio_x = 120
    inicio_y = 70
    altura_linha = 38

    barras = []

    for indice, (pais, total) in enumerate(paises):
        y = inicio_y + indice * altura_linha
        largura_barra = round((total / maior_valor) * 620)

        barras.append(f"""
        <text x="30" y="{y + 22}" font-size="16" fill="#1f2937">{pais}</text>
        <rect x="{inicio_x}" y="{y}" width="{largura_barra}" height="26" fill="#2563eb" rx="3"></rect>
        <text x="{inicio_x + largura_barra + 12}" y="{y + 20}" font-size="15" fill="#111827">{formatar_inteiro(total)}</text>
        """)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">
    <rect width="100%" height="100%" fill="#f8fafc"></rect>
    <text x="30" y="38" font-size="24" font-family="Arial" fill="#111827">Top 10 paises por quantidade de reservas</text>
    <g font-family="Arial">{''.join(barras)}</g>
</svg>"""

    caminho = salvar_svg("top-paises.svg", svg)
    print(f"Grafico salvo em: {caminho}")
    print("Abra esse arquivo no navegador para visualizar.")


def gerar_grafico_cancelamentos(dados):
    mostrar_titulo("Gerando grafico de comparacao entre os hoteis")

    hoteis = {}

    for linha in dados:
        hotel = linha["hotel"]
        hoteis.setdefault(hotel, {
            "reservas": 0,
            "cancelamentos": 0,
            "soma_diarias": 0,
            "soma_antecedencia": 0,
        })

        hoteis[hotel]["reservas"] += 1
        hoteis[hotel]["cancelamentos"] += int(linha.get("is_canceled") or 0)
        hoteis[hotel]["soma_diarias"] += float(linha.get("adr") or 0)
        hoteis[hotel]["soma_antecedencia"] += int(linha.get("lead_time") or 0)

    comparacao = []

    for hotel, dados_hotel in sorted(hoteis.items()):
        total = dados_hotel["reservas"]
        comparacao.append({
            "hotel": hotel,
            "reservas": total,
            "cancelamentos": dados_hotel["cancelamentos"],
            "diaria_media": dados_hotel["soma_diarias"] / total,
            "antecedencia_media": dados_hotel["soma_antecedencia"] / total,
        })

    metricas = [
        ("reservas", "Reservas"),
        ("cancelamentos", "Cancelamentos"),
        ("diaria_media", "Diaria media"),
        ("antecedencia_media", "Antecedencia media"),
    ]

    maiores = {
        chave: max(hotel[chave] for hotel in comparacao)
        for chave, _ in metricas
    }

    largura = 900
    altura = 520
    grupos = []

    for indice, (chave, rotulo) in enumerate(metricas):
        y = 105 + indice * 88
        grupos.append(f'<text x="30" y="{y + 26}" font-size="16" fill="#111827">{rotulo}</text>')

        for posicao, hotel in enumerate(comparacao):
            largura_barra = round((hotel[chave] / maiores[chave]) * 520)
            x = 210
            cor = "#2563eb" if posicao == 0 else "#16a34a"
            deslocamento = posicao * 34
            valor = hotel[chave]

            if chave in ("diaria_media", "antecedencia_media"):
                texto_valor = formatar_decimal(valor)
            else:
                texto_valor = formatar_inteiro(int(valor))

            grupos.append(f"""
            <rect x="{x}" y="{y + deslocamento}" width="{largura_barra}" height="24" fill="{cor}" rx="3"></rect>
            <text x="{x + largura_barra + 12}" y="{y + deslocamento + 18}" font-size="14" fill="#111827">{texto_valor}</text>
            """)

    legenda = []

    for posicao, hotel in enumerate(comparacao):
        cor = "#2563eb" if posicao == 0 else "#16a34a"
        x = 30 + posicao * 190
        legenda.append(f"""
        <rect x="{x}" y="62" width="18" height="18" fill="{cor}"></rect>
        <text x="{x + 26}" y="77" font-size="15" font-family="Arial" fill="#111827">{hotel["hotel"]}</text>
        """)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">
    <rect width="100%" height="100%" fill="#f8fafc"></rect>
    <text x="30" y="38" font-size="24" font-family="Arial" fill="#111827">Comparacao entre City Hotel e Resort Hotel</text>
    {''.join(legenda)}
    <g font-family="Arial">{''.join(grupos)}</g>
</svg>"""

    caminho = salvar_svg("comparacao-hoteis.svg", svg)
    print(f"Grafico salvo em: {caminho}")
    print("Abra esse arquivo no navegador para visualizar.")


def mostrar_menu():
    print()
    print("O que voce quer analisar?")
    print("1 - Agrupar reservas por tipo de hotel")
    print("2 - Listar top 10 paises com mais reservas")
    print("3 - Comparar City Hotel e Resort Hotel")
    print("4 - Analisar paises usando conjuntos")
    print("5 - Gerar grafico de top paises")
    print("6 - Gerar grafico de comparacao entre os hoteis")
    print("0 - Sair")


def executar_opcao(opcao, dados):
    opcoes = {
        "1": agrupar_por_hotel,
        "2": listar_top_paises,
        "3": comparar_hoteis,
        "4": analisar_paises_com_conjuntos,
        "5": gerar_grafico_top_paises,
        "6": gerar_grafico_cancelamentos,
    }

    funcao = opcoes.get(opcao)

    if not funcao:
        print("Nao encontrei essa opcao. Escolha um numero do menu.")
        return

    funcao(dados)


def main():
    if not ARQUIVO_DATASET.exists():
        print(f"Nao encontrei o dataset em: {ARQUIVO_DATASET}")
        return

    dados = carregar_dados()
    resumo_dataset(dados)

    while True:
        mostrar_menu()
        opcao = input("Digite a opcao desejada: ").strip()

        if opcao == "0":
            print("Programa finalizado.")
            break

        executar_opcao(opcao, dados)


if __name__ == "__main__":
    main()
