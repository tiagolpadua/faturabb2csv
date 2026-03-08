# faturabb2csv

Conversor de fatura do Banco do Brasil (PDF) para CSV.

## Requisitos

- Python 3.10+

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate  # no Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

Alternativa com `pyproject.toml`:

```bash
pip install .
```

Para ambiente de desenvolvimento (com testes):

```bash
pip install -r requirements-dev.txt
```

## Uso

Com caminhos padrão (usa `input/fatura.pdf` ou, se não existir, seleciona o PDF mais recente em `input/`):

```bash
python convert.py
```

Com caminhos explícitos:

```bash
python convert.py input/fatura.pdf output/fatura.csv
```

## Testes

```bash
pytest
```

ou:

```bash
python -m pytest
```

## Estrutura esperada

- `input/`: PDFs de entrada (não versionados)
- `output/`: CSVs gerados (não versionados)

## Boas práticas adotadas

- `pyproject.toml` para metadados e dependências do projeto
- `requirements.txt` para instalação rápida
- `.gitignore` com regras para artefatos locais e arquivos temporários
- CLI com `argparse`, validação de entrada e criação automática de diretório de saída

## Limitações atuais

- O parser foi desenhado para o layout textual atual da fatura BB.
- Mudanças no layout do PDF podem exigir ajustes nas expressões regulares/categorias.
