import re

# Primeira hipótese: considera letras, números e "_" como caracteres
# que não podem aparecer imediatamente antes ou depois do código.
PADRAO_INICIAL = re.compile(
    r"(?<![A-Za-z0-9_])CH-[0-9]{4}(?![A-Za-z0-9_])"
)

# Versão refinada: utiliza \w para considerar também caracteres Unicode.
PADRAO_FINAL = re.compile(
    r"""
    (?<!\w)     # Não pode haver letra, dígito ou "_" imediatamente antes
    CH-         # Prefixo fixo em maiúsculo
    [0-9]{4}    # Exatamente quatro algarismos ASCII
    (?!\w)      # Não pode haver letra, dígito ou "_" imediatamente depois
    """,
    re.VERBOSE,
)

CASOS_TESTE = {
    "": [],
    "Chamado CH-2048 aberto hoje.": ["CH-2048"],
    "Verificar urgência (CH-0007).": ["CH-0007"],
    "Códigos CH-1001 e CH-1002.": ["CH-1001", "CH-1002"],
    "CH-1234 no início e no fim CH-5678": ["CH-1234", "CH-5678"],
    "Repetido: CH-2048 e CH-2048": ["CH-2048", "CH-2048"],
    "XCH-2048": [],
    "Código ÁCH-2048 invalidado": [],
    "CH-2048ç": [],
    "ID_CH-2048": [],
    "CH-20480": [],
    "CH-20A8": [],
    "CH-99": [],
    "CH-１２３４": [],
    "(CH-0007)!": ["CH-0007"],
}


def demonstrar_refinamento():
    texto = "Código ÁCH-2048 invalidado"
    esperado = []

    resultado_inicial = PADRAO_INICIAL.findall(texto)
    resultado_final = PADRAO_FINAL.findall(texto)

    print("Contraexemplo da primeira hipótese")
    print(f"Entrada: {texto!r}")
    print(f"Obtido: {resultado_inicial}")
    print(f"Esperado: {esperado}")

    print("\nApós o refinamento")
    print(f"Obtido: {resultado_final}")

    assert resultado_final == esperado


def testar_padrao():
    for texto, esperado in CASOS_TESTE.items():
        resultado = PADRAO_FINAL.findall(texto)

        assert resultado == esperado, (
            f"Falha no teste: {texto!r}\n"
            f"Obtido: {resultado}\n"
            f"Esperado: {esperado}"
        )

    print(f"\nTodos os {len(CASOS_TESTE)} testes da versão final passaram.")


if __name__ == "__main__":
    demonstrar_refinamento()
    testar_padrao()