#trada trada
import re
from datetime import date, timedelta

EPOCH = date(2026, 1, 4)

MESES = [
    "Kirkeiro", "Pigueiro", "Pianqueiro",
    "Tradeiro", "Desfoqueiro", "Obmeiro",
    "Metembro", "Uvembro", "Betembro",
    "Fembeiro", "Skibideiro", "Aurembro",
    "Sayromeiro"
]

MESES_CG = [
    "Janeiro", "Fevereiro", "Março",
    "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro",
    "Outubro", "Novembro", "Dezembro"
]

DIAS = [
    "Piguel-feira", "Israel-feira",
    "Alerta-feira", "Quebra-feira",
    "Cu-feira", "Uma-feira", "Sai-feira"
]

ABREVIACOES_DIAS = ["DOM", "SEG", "TER", "QUA", "QUI", "SEX", "SÁB"]


# ---------- Lógica ----------

def converter_mes(texto):
    texto = texto.strip().lower()

    if texto.isdigit():
        return int(texto)

    correspondencias = [
        i + 1 for i, mes in enumerate(MESES)
        if len(texto) >= 3 and mes.lower().startswith(texto)
    ]

    if len(correspondencias) != 1:
        raise ValueError("Mês inválido!")

    return correspondencias[0]


def converter_data(dia, mes, ano, orientacao):
    """Converte uma data do C.D. em número de dias desde o marco zero."""
    orientacao = orientacao.strip().lower()

    if not (1 <= dia <= 28 and 1 <= mes <= 13):
        raise ValueError("Data inválida!")

    if orientacao not in ("aq", "dq"):
        raise ValueError("Orientação inválida!")

    if ano < 0:
        raise ValueError("Digite o ano sem sinal negativo!")

    if orientacao == "aq":
        if ano == 0:
            raise ValueError("Não existe ano 0 aQ!")
        ano = -ano

    return ano * 364 + (mes - 1) * 28 + dia - 1


def interpretar_data_cg(texto):
    """Devolve as datas possíveis para o texto (duas se for ambíguo)."""
    partes = re.findall(r"\d+", texto)

    if not re.fullmatch(r"[\d\s/.,;-]+", texto) or not partes:
        raise ValueError("Use apenas números e separadores!")

    if len(partes) == 1 and len(partes[0]) == 8:
        t = partes[0]
        tentativas = [
            (t[:4], t[4:6], t[6:]),   # AAAA MM DD
            (t[4:], t[2:4], t[:2]),   # DD MM AAAA
            (t[4:], t[:2], t[2:4]),   # MM DD AAAA
        ]
    elif len(partes) == 3 and len(partes[0]) == 4:
        a, m, d = partes
        tentativas = [(a, m, d)]
    elif len(partes) == 3 and len(partes[2]) == 4:
        x, y, a = partes
        tentativas = [(a, y, x), (a, x, y)]
    else:
        raise ValueError("Formato não reconhecido! Use o ano com 4 dígitos.")

    datas = []
    for a, m, d in tentativas:
        try:
            data = date(int(a), int(m), int(d))
        except ValueError:
            continue
        if data not in datas:
            datas.append(data)

    if not datas:
        raise ValueError("Essa data não existe!")

    return datas


def interpretar_data_cd(texto):
    """Lê uma data do C.D. na ordem dia, mês, ano e orientação."""
    texto = re.sub(r"\bde\b", " ", texto.strip().lower())
    achado = re.fullmatch(r"(.*?)[\s/.,;-]*(aq|dq)", texto.strip())

    if not achado:
        raise ValueError("Termine a data com dQ ou aQ!")

    corpo, orientacao = achado.groups()

    if re.search(r"[\s/.,;]-\d+\s*$", corpo):
        raise ValueError("Digite o ano sem sinal negativo!")

    partes = re.findall(r"\d+|[^\W\d_]+", corpo)

    if len(partes) == 1 and re.fullmatch(r"\d{8}", partes[0]):
        t = partes[0]
        partes = [t[:2], t[2:4], t[4:]]

    if len(partes) != 3 or not (partes[0].isdigit() and partes[2].isdigit()):
        raise ValueError("Formato não reconhecido! Use dia, mês, ano.")

    dia, mes, ano = partes
    return converter_data(int(dia), converter_mes(mes), int(ano), orientacao)


def separar_data_cd(n):
    ano, resto = divmod(n, 364)
    mes, dia = divmod(resto, 28)
    orientacao = "aQ" if ano < 0 else "dQ"
    return dia + 1, mes + 1, abs(ano), orientacao


def formatar_data_cd(n):
    dia, mes, ano, orientacao = separar_data_cd(n)
    return f"{dia} de {MESES[mes - 1]} de {ano} {orientacao}"


def formatar_data_cd_numerica(n):
    dia, mes, ano, orientacao = separar_data_cd(n)
    return f"{dia:02d}/{mes:02d}/{ano} {orientacao}"


def formatar_data_cg(data):
    return f"{data.day} de {MESES_CG[data.month - 1]} de {data.year}"


def numero_de_hoje():
    return (date.today() - EPOCH).days


# ---------- Interface ----------

def obter_data_cd():
    print("Formato: DD MM AAAA dQ/aQ (mês em número, nome ou abreviação)")
    print("Exemplos: 26/12/0 dQ | 26,aur,0,dq | 26 de Aurembro de 0 dQ")
    print("          26120000 dQ (sem separadores: ano com 4 dígitos)")
    return interpretar_data_cd(input("Data C.D.: "))


def obter_data_cg():
    print("Formatos: DD MM AAAA | MM DD AAAA | AAAA MM DD")
    print("Exemplos: 03/12/2026 | 2026-12-03 | 3,12,2026 | 03122026")
    datas = interpretar_data_cg(input("Data C.G.: ").strip())

    if len(datas) == 1:
        return datas[0]

    print("\nEssa data é ambígua. Qual você quis dizer?")
    for i, data in enumerate(datas, 1):
        print(f"{i} - {formatar_data_cg(data)}")

    escolha = input("Escolha: ").strip()

    if escolha not in [str(i) for i in range(1, len(datas) + 1)]:
        raise ValueError("Escolha inválida!")

    return datas[int(escolha) - 1]


def cg_cd():
    try:
        n = (obter_data_cg() - EPOCH).days

        print()
        print(formatar_data_cd(n))
        print(formatar_data_cd_numerica(n))
        print(DIAS[n % 7])

    except ValueError as erro:
        print("Data inválida!", erro)


def cd_cg():
    try:
        n = obter_data_cd()
        data = EPOCH + timedelta(days=n)

        print()
        print(formatar_data_cg(data))
        print(data.strftime("%d/%m/%Y"))
        print(DIAS[n % 7])

    except (ValueError, OverflowError) as erro:
        print("Data inválida!", erro)


def data_hoje():
    n = numero_de_hoje()

    print("\n========== DATA DE HOJE ==========")
    print("C.G.:", date.today().strftime("%d/%m/%Y"))
    print("C.D.:", formatar_data_cd(n))
    print(DIAS[n % 7])


def diferenca_datas():
    try:
        print("\n========== PRIMEIRA DATA ==========")
        primeira = obter_data_cd()

        print("\n========== SEGUNDA DATA ==========")
        segunda = obter_data_cd()

        diferenca = segunda - primeira
        anos, dias = divmod(abs(diferenca), 364)

        print("\n========== DIFERENÇA ENTRE DATAS ==========")
        print("Primeira data:", formatar_data_cd(primeira))
        print("Segunda data:", formatar_data_cd(segunda))
        print("Diferença:", abs(diferenca), "dias")

        if diferenca > 0:
            print("A segunda data acontece depois da primeira.")
        elif diferenca < 0:
            print("A segunda data acontece antes da primeira.")
        else:
            print("As duas datas são iguais.")

        print("Equivalente a:", anos, "anos completos e", dias, "dias.")

    except ValueError as erro:
        print("Entrada inválida!", erro)


def contagem_regressiva():
    try:
        print("\n========== DATA DE DESTINO ==========")
        destino = obter_data_cd()

        hoje = numero_de_hoje()
        diferenca = destino - hoje

        print("\n========== CONTAGEM REGRESSIVA ==========")
        print("Hoje:", formatar_data_cd(hoje))
        print("Destino:", formatar_data_cd(destino))

        if diferenca > 0:
            print(f"Faltam {diferenca} dias!")
        elif diferenca < 0:
            print(f"Essa data passou há {abs(diferenca)} dias!")
        else:
            print("Essa data é hoje!")

    except ValueError as erro:
        print("Entrada inválida!", erro)


def calculadora_datas():
    try:
        print("\n========== CALCULADORA DE DATAS ==========")
        inicial = obter_data_cd()
        quantidade = int(input("\nQuantidade de dias (+/-): "))
        resultado = inicial + quantidade

        print("\n========== RESULTADO ==========")
        print("Data inicial:", formatar_data_cd(inicial))
        print("Operação:", f"{quantidade:+d} dias")
        print("Data resultante:", formatar_data_cd(resultado))
        print(DIAS[resultado % 7])
        print("Data C.G.:", formatar_data_cg(EPOCH + timedelta(days=resultado)))

    except (ValueError, OverflowError) as erro:
        print("Entrada inválida ou data fora do intervalo suportado!", erro)


def informacoes():
    print("""
O Calendário do Desfoco (C.D.) possui 364 dias,
divididos em 13 meses de 28 dias (4 semanas).

* Marco zero: 4 de janeiro de 2026 = 1 de Kirkeiro
  de 0 dQ. (Dia da Quebra do Desfocômetro)

* Anos: dQ = depois da Quebra; aQ = antes da Quebra.
  O ano anterior a 0 dQ é 1 aQ.

* Numeração: meses de 1 a 13 e dias de 1 a 28.
""")

    print("* Meses:")
    for numero, mes in enumerate(MESES, 1):
        print(f"    {numero:2} {mes:<13} ({mes[:3].upper()})")

    print("\n* Semanas:")
    for dia, abreviacao in zip(DIAS, ABREVIACOES_DIAS):
        print(f"    * {dia:<13} ({abreviacao})")


def main():
    opcoes = {
        "1": ("C.G. para C.D.", cg_cd),
        "2": ("C.D. para C.G.", cd_cg),
        "3": ("Informações do calendário", informacoes),
        "4": ("Data de hoje", data_hoje),
        "5": ("Diferença entre datas", diferenca_datas),
        "6": ("Contagem regressiva", contagem_regressiva),
        "7": ("Calculadora de datas", calculadora_datas),
    }

    while True:
        print("\n=== CALENDÁRIO DO DESFOCO ===")
        for numero, (nome, _) in opcoes.items():
            print(f"{numero} - {nome}")
        print("0 - Sair")

        op = input("\nEscolha: ").strip()

        if op == "0":
            break
        elif op in opcoes:
            opcoes[op][1]()
        else:
            print("Opção inválida!")


if __name__ == "__main__":
    main()
