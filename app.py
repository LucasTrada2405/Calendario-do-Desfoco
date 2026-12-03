"""Ponte entre o calendário em Python e a interface em JavaScript."""
import json
from datetime import date, timedelta

from pyscript import window
from pyscript.ffi import create_proxy

import calendario_do_desfoco as cd


def info_dia(n):
    data = cd.EPOCH + timedelta(days=n)
    dia, mes, ano, orientacao = cd.separar_data_cd(n)
    return {
        "n": n,
        "dia": dia,
        "mes": mes,
        "ano": n // 364,
        "cd": f"{cd.DIAS[n % 7]}, {cd.formatar_data_cd(n)}",
        "cg": cd.formatar_data_cg(data),
        "curta": f"{data.day:02d}/{data.month:02d}",
        "feriado": "Dia da Quebra" if (dia, mes) == (1, 1) else "",
    }


def obter_dia(n):
    return json.dumps(info_dia(int(n)))


def obter_mes(ano, mes):
    inicio = int(ano) * 364 + (int(mes) - 1) * 28
    ano = int(ano)
    return json.dumps({
        "titulo": f"{cd.MESES[int(mes) - 1]} de {abs(ano)} {'aQ' if ano < 0 else 'dQ'}",
        "semana": cd.ABREVIACOES_DIAS,
        "dias": [info_dia(inicio + i) for i in range(28)],
    })


def numero_hoje():
    return cd.numero_de_hoje()


def numero_de_data(texto):
    return (date.fromisoformat(str(texto)) - cd.EPOCH).days


window.desfoco = create_proxy(obter_dia)
window.desfocoMes = create_proxy(obter_mes)
window.desfocoHoje = create_proxy(numero_hoje)
window.desfocoData = create_proxy(numero_de_data)
window.iniciarAgenda()
