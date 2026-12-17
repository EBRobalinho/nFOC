# nFOC: Protótipo do aplicativo das Matérias de concreto do ITA

Protótipo em Python para análise não linear de seções transversais de concreto armado sob força normal e flexão oblíqua (N, Mx, My) e para uma análise simplificada de pilares esbeltos com efeitos de segunda ordem.

> Projeto acadêmico em desenvolvimento. O código é um protótipo de pesquisa; a interface e a validação ainda estão em construção.

## Conteúdo

| Arquivo | Descrição |
|---|---|
| [`main.py`](main.py) | Núcleo mecânico: modelos de concreto e aço, propriedades geométricas do polígono, integração da seção, Jacobiana e solver de Newton–Raphson. |
| [`dif_finitas.py`](dif_finitas.py) | Análise de pilar esbelto: integra curvaturas ao longo da altura e itera os efeitos de segunda ordem (P-Δ/P-δ). |
| [`front.py`](front.py) | Esboço de interface Streamlit; atualmente só lê e plota `position.xlsx`. |
| [`teste.ipynb`](teste.ipynb) | Exemplos de seção retangular, seção vazada e chamada da análise de pilar. |
| [`teste2.ipynb`](teste2.ipynb) | Geração de curva de interação Mx × My para um N fixo. |
| [`position.xlsx`](position.xlsx) | Exemplo de entrada: seção retangular 0,2 × 0,5 m com 4 barras. |
| [`seccao_vazada.xlsx`](seccao_vazada.xlsx) | Exemplo de entrada: seção vazada 7 × 2 m com 20 barras. |

## Como executar

Requisitos: Python 3.11 ou superior (o código usa `match`) e as bibliotecas de `requirements.txt`.

```bash
pip install -r requirements.txt
```

Os notebooks devem ser executados com a pasta do repositório como diretório de trabalho, pois leem os arquivos Excel por caminho relativo:

```bash
jupyter notebook
# abra teste.ipynb ou teste2.ipynb
```

Para ver o esboço de interface:

```bash
streamlit run front.py
```

O `front.py` lê `position.xlsx`; ele ainda não chama o solver.

## Formato da entrada

- **Planilha1** (concreto): vértices do polígono com coordenadas X e Y em metros. O primeiro vértice deve ser repetido no final (o código não fecha o laço sozinho). Vazios são representados no mesmo laço, com segmentos de ida e volta; múltiplos polígonos separados não são suportados.
- **Planilha2** (aço): posições X e Y das barras. O código acrescenta a coluna de área das barras (m²) a partir dos diâmetros informados.
- Unidades: coordenadas em m, tensões em MPa, forças em MN, momentos em MN·m e deformações em ‰.

## Unidades e convenções

- Materiais: aço CA-50 (`fyk = 500 MPa`); `fck` informado em MPa; coeficientes de ponderação `γc` e `γs` aplicados no cálculo.
- Deformação na seção: `ε(x, y) = ε0 + ky·x − kx·y`, com `kx` e `ky` em ‰/m.
- Resultantes: `N = ∫σ dA`, `Mx = −∫σ·y dA`, `My = +∫σ·x dA`.
- O concreto não resiste à tração; o aço é elástico-perfeitamente plástico.
- As resistências de cálculo já incluem `γc` e `γs`; as ações solicitantes devem ser fornecidas já majoradas.

## Estado atual e limitações

- O solver de seção convergiu nos exemplos retangular e vazado; no retangular, os resultantes do concreto bateram com uma integração por fibras.
- A análise de pilar funcionou no exemplo com `m = 10`, mas é lenta com `m` grande (o notebook original com `m = 100` foi interrompido).
- `newton_raphson` não devolve um indicador explícito de convergência e a lei do concreto não corta em `εcu` no solver geral.
- `front.py` é apenas uma visualização da entrada; a edição de dados e a ligação com o solver ainda não existem.
- O modelo de pilar assume base engastada e momento de primeira ordem constante.
- Ainda não foram incluídos fluência, retração, enrijecimento à tração, confinamento, cisalhamento ou fadiga.

## Próximos passos

1. Ligar o `front.py` ao solver e permitir editar/salvar as entradas.
2. Tornar o `newton_raphson` mais robusto (status de convergência, limites de deformação).
3. Melhorar o desempenho da análise de pilar (evitar `pd.concat` linha a linha e limitar as iterações).
4. Adicionar casos de teste e documentar a norma adotada.
