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

# Dias ajustados para um tom profissional mantendo a identidade
DIAS = [
    "Início-feira", "Progresso-feira",
    "Foco-feira", "Centro-feira",
    "Avanço-feira", "Impacto-feira", "Desfecho-feira"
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
    """Devolve as datas possíveis para o texto."""
    partes = re.findall(r"\d+", texto)

    if not re.fullmatch(r"[\d\s/.,;-]+", texto) or not partes:
        raise ValueError("Use apenas números e separadores!")

    if len(partes) == 1 and len(partes[0]) == 8:
        t = partes[0]
        tentativas = [
            (t[:4], t[4:6], t[6:]),   
            (t[4:], t[2:4], t[:2]),   
            (t[4:], t[:2], t[2:4]),   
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
    """Lê uma data do C.D."""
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


def informacoes():
    print("""
O Calendário do Desfoco (C.D.) possui 364 dias,
divididos em 13 meses de 28 dias (4 semanas).
""")
