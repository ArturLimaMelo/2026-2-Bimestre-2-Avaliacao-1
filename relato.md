# Relato — Engenharia de Prompts e Expressões Regulares em Python

**Integrantes:** Artur Lima Melo, Caio Lucas Alves de Oliveira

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