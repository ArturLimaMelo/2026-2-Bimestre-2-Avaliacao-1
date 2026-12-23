# Relato — Engenharia de Prompts e Expressões Regulares em Python

**Integrantes:** [preencher com os nomes dos integrantes]

## 1. Requisito em linguagem natural

O objetivo é desenvolver uma expressão regular em Python capaz de identificar códigos de chamados no formato `CH-` seguido de exatamente quatro algarismos.

A expressão deve reconhecer os códigos mesmo quando estiverem acompanhados de pontuação, parênteses ou outros separadores. Também deve impedir correspondências parciais quando houver letras, números ou sublinhados imediatamente antes ou depois do código.

### Exemplos positivos

- `CH-2048`
- `(CH-0007)`
- `Chamado CH-1234 aberto.`
- `Códigos CH-1001 e CH-1002.`

### Exemplos negativos

- `XCH-2048`: possui uma letra antes do código.
- `CH-20480`: possui cinco algarismos.
- `CH-20A8`: contém uma letra entre os algarismos.
- `CH-99`: possui apenas dois algarismos.
- `ID_CH-2048`: possui um sublinhado antes do código.

## 2. Evolução dos prompts e das respostas

### Prompt inicial

O primeiro pedido foi genérico, solicitando uma expressão regular para encontrar códigos no formato `CH-0000`.

Essa solicitação não apresentava todos os critérios necessários, como a quantidade exata de algarismos e a proibição de correspondências parciais.

Uma primeira expressão possível seria:

```python
import re

padrao = re.compile(r"CH-[0-9]{4}")
```

Esse padrão identifica o prefixo `CH-` seguido de quatro algarismos, mas não verifica os caracteres imediatamente anteriores e posteriores ao código.

### Prompt estruturado

O pedido foi refinado para especificar:

- O prefixo deve ser exatamente `CH-`.
- Devem existir exatamente quatro algarismos ASCII.
- Devem ser aceitos separadores como espaços e pontuação.
- Não pode haver letras, números ou sublinhados imediatamente antes ou depois do código.
- A expressão deve funcionar com textos que contenham vários códigos.

A primeira hipótese refinada foi:

```python
PADRAO_INICIAL = re.compile(
    r"(?<![A-Za-z0-9_])CH-[0-9]{4}(?![A-Za-z0-9_])"
)
```

Essa expressão considera letras ASCII, números e sublinhados nas verificações de limite.

## 3. Testes, contraexemplo e refinamento

Durante os testes, foi identificado um problema com caracteres acentuados.

### Contraexemplo

Entrada:

`Código ÁCH-2048 invalidado`

Resultado da primeira hipótese:

```text
['CH-2048']
```

Resultado esperado:

```text
[]
```

O problema ocorreu porque `[A-Za-z]` considera apenas letras ASCII sem acentos.

### Refinamento do prompt

Foi solicitado que a expressão também considerasse caracteres Unicode, impedindo que códigos fossem identificados quando estivessem junto de letras acentuadas.

A expressão foi refinada para:

```python
PADRAO_FINAL = re.compile(
    r"""
    (?<!\w)
    CH-
    [0-9]{4}
    (?!\w)
    """,
    re.VERBOSE,
)
```

A utilização de `\w` permite considerar letras Unicode, números e o caractere `_`.

### Casos de teste

| Entrada | Resultado esperado |
|---|---|
| `CH-2048` | `CH-2048` |
| `(CH-0007)` | `CH-0007` |
| `CH-1001 e CH-1002` | Ambos os códigos |
| `XCH-2048` | Nenhum |
| `CH-20480` | Nenhum |
| `CH-20A8` | Nenhum |
| `CH-99` | Nenhum |
| `ÁCH-2048` | Nenhum |
| `CH-2048ç` | Nenhum |
| `ID_CH-2048` | Nenhum |
| `CH-１２３４` | Nenhum |
| Texto vazio | Nenhum |

Também foram testados códigos repetidos, códigos no início e no fim do texto e códigos acompanhados de pontuação.

**Resultado:** os 15 testes automatizados implementados no arquivo `main.py` passaram.

## 4. Revisão de legibilidade, riscos e alternativas

### Legibilidade

A versão final utiliza `re.VERBOSE`, que permite organizar a expressão em várias linhas e adicionar comentários. Isso facilita a compreensão e a manutenção do código.

### Quantificadores e verificações

- `[0-9]{4}` exige exatamente quatro algarismos ASCII.
- `(?<!\w)` verifica se não existe um caractere de palavra imediatamente antes do código.
- `(?!\w)` verifica se não existe um caractere de palavra imediatamente depois.
- `re.VERBOSE` permite escrever a expressão de maneira mais organizada.

Os trechos `(?<!\w)` e `(?!\w)` são, respectivamente, lookbehind negativo e lookahead negativo. Eles verificam os limites sem consumir os caracteres vizinhos.

### Desempenho e riscos

A expressão utiliza uma estrutura simples, com verificações de posição e uma quantidade fixa de algarismos. Não possui repetições complexas ou alternativas aninhadas que provoquem backtracking excessivo. Portanto, o risco de ReDoS nesse padrão é baixo.

### Alternativa sem regex

Para esse problema específico, também seria possível utilizar métodos de string do Python, como `split()` e verificações com `startswith()`. Entretanto, a expressão regular torna mais simples localizar vários códigos dentro de um texto maior.

Regex não é a melhor opção para todas as situações. Estruturas aninhadas, como HTML e XML, devem ser tratadas preferencialmente com parsers específicos. Para dados estruturados, como JSON, também é melhor utilizar o parser apropriado.

## 5. Versão final, limitações e declaração de uso de IA

### Versão final

```python
import re

PADRAO_FINAL = re.compile(
    r"""
    (?<!\w)     # Não pode haver letra, dígito ou "_" imediatamente antes
    CH-         # Prefixo fixo em maiúsculo
    [0-9]{4}    # Exatamente quatro algarismos ASCII
    (?!\w)      # Não pode haver letra, dígito ou "_" imediatamente depois
    """,
    re.VERBOSE,
)

texto = "Chamados CH-2048 e CH-0007 foram registrados."

codigos = PADRAO_FINAL.findall(texto)

print(codigos)
```

Saída esperada:

```text
['CH-2048', 'CH-0007']
```

### Limitações

A expressão reconhece apenas códigos com o prefixo maiúsculo `CH-` e quatro algarismos ASCII. Não reconhece formatos diferentes, como `ch-2048`, `CH-12345` ou `CH-20A8`.

Como `\w` também considera caracteres Unicode que são classificados como caracteres de palavra, a expressão impede que letras acentuadas fiquem imediatamente junto do código. Caso o formato dos códigos seja alterado, será necessário adaptar a expressão regular.

### Declaração de uso de IA

Foi utilizada inteligência artificial como apoio na elaboração e no refinamento dos prompts, na construção da expressão regular e na identificação de possíveis casos de erro.

Os testes foram executados em Python para verificar se a expressão atendia aos requisitos. A solução foi revisada para compreender o funcionamento dos recursos utilizados e validar os resultados.

## 6. Simulação do chat com a IA

A seguir, apresenta-se uma simulação das interações que representam as solicitações feitas à inteligência artificial durante as etapas de desenvolvimento da atividade.

**Observação:** este diálogo é fictício e foi elaborado para documentar didaticamente o processo de refinamento da solução. Não representa um histórico literal de mensagens.

### 6.1. Primeiro pedido: criação da expressão regular

**Usuário:**

Preciso criar uma expressão regular em Python para identificar códigos de chamados no formato `CH-` seguido de quatro números. Pode me ajudar a montar essa expressão?

**IA:**

Uma primeira solução seria:

```python
import re

padrao = re.compile(r"CH-[0-9]{4}")
```

Esse padrão procura o prefixo `CH-` seguido de exatamente quatro algarismos. Entretanto, ele ainda pode encontrar correspondências parciais dentro de textos maiores.

### 6.2. Segundo pedido: melhorar os critérios

**Usuário:**

Quero evitar correspondências parciais. Por exemplo, `XCH-2048` e `CH-20480` não devem ser reconhecidos. Também quero aceitar códigos entre parênteses ou acompanhados de pontuação. Como podemos melhorar?

**IA:**

Podemos utilizar lookbehind e lookahead negativos para verificar os caracteres imediatamente anteriores e posteriores ao código.

Uma primeira hipótese seria:

```python
import re

padrao = re.compile(
    r"(?<![A-Za-z0-9_])CH-[0-9]{4}(?![A-Za-z0-9_])"
)
```

Assim, o padrão impede que letras ASCII, números ou sublinhados estejam imediatamente antes ou depois do código.

### 6.3. Terceiro pedido: identificar problemas nos testes

**Usuário:**

Testei a expressão com o texto `Código ÁCH-2048 invalidado`, mas ela reconheceu `CH-2048`. Isso deveria ser inválido, pois existe uma letra antes do código. Como corrigir?

**IA:**

O problema é que `[A-Za-z]` considera apenas letras ASCII sem acentos.

Em Python, podemos utilizar `\w`, que considera letras Unicode, números e o caractere `_`.

A expressão refinada fica:

```python
import re

padrao = re.compile(
    r"""
    (?<!\w)
    CH-
    [0-9]{4}
    (?!\w)
    """,
    re.VERBOSE,
)
```

Agora, o padrão também impede correspondências junto de letras acentuadas.

### 6.4. Quarto pedido: revisar os casos de teste

**Usuário:**

Quero testar se a expressão realmente atende aos requisitos. Pode sugerir casos positivos e negativos, incluindo texto vazio, códigos repetidos e números com algarismos Unicode?

**IA:**

Sim. Recomendo testar códigos válidos e inválidos, incluindo:

- `CH-2048`
- `(CH-0007)`
- `CH-1001 e CH-1002`
- `XCH-2048`
- `CH-20480`
- `CH-20A8`
- `CH-99`
- `ÁCH-2048`
- `CH-2048ç`
- `ID_CH-2048`
- `CH-１２３４`
- Texto vazio.

Também é importante testar códigos repetidos e códigos acompanhados de pontuação.

### 6.5. Quinto pedido: analisar legibilidade e limitações

**Usuário:**

A expressão está adequada para a entrega? Explique os recursos utilizados, os riscos de desempenho e se existe alguma alternativa sem regex.

**IA:**

A expressão é adequada para o formato solicitado.

- `(?<!\w)`: impede caracteres de palavra imediatamente antes do código.
- `CH-`: identifica o prefixo fixo.
- `[0-9]{4}`: exige exatamente quatro algarismos ASCII.
- `(?!\w)`: impede caracteres de palavra imediatamente depois.
- `re.VERBOSE`: permite organizar a expressão em várias linhas e adicionar comentários.

O padrão é simples e não apresenta uma estrutura complexa de repetições que provoque backtracking excessivo.

Uma alternativa seria utilizar métodos de string, como `split()` e `startswith()`. Entretanto, regex facilita a localização de vários códigos dentro de um texto.

### 6.6. Sexto pedido: organizar a versão final

**Usuário:**

Agora reúna a expressão regular final e um exemplo completo em Python, com testes automatizados para verificar os casos positivos e negativos.

**IA:**

A versão final pode ser organizada assim:

```python
import re

PADRAO_FINAL = re.compile(
    r"""
    (?<!\w)
    CH-
    [0-9]{4}
    (?!\w)
    """,
    re.VERBOSE,
)

CASOS_TESTE = {
    "": [],
    "Chamado CH-2048 aberto hoje.": ["CH-2048"],
    "(CH-0007)": ["CH-0007"],
    "CH-1001 e CH-1002": ["CH-1001", "CH-1002"],
    "XCH-2048": [],
    "CH-20480": [],
    "CH-20A8": [],
    "CH-99": [],
    "Código ÁCH-2048": [],
    "CH-2048ç": [],
    "ID_CH-2048": [],
    "CH-１２３４": [],
}

for texto, esperado in CASOS_TESTE.items():
    resultado = PADRAO_FINAL.findall(texto)

    assert resultado == esperado, (
        f"Falha: {texto!r} | "
        f"Obtido: {resultado} | "
        f"Esperado: {esperado}"
    )

print("Todos os testes passaram!")
```

A expressão final atende aos critérios definidos e pode ser utilizada na implementação da atividade.
