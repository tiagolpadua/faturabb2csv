# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Running

```bash
python convert.py                                    # usa input/fatura.pdf automaticamente
python convert.py input/fatura.pdf output/fatura.csv # caminhos explícitos
```

## Architecture

Single-file project: all logic lives in `convert.py`.

Parsing pipeline:
1. `pdfplumber` extracts text page by page
2. Lines before `"Lançamentos nesta fatura"` are skipped; lines after `"Total da Fatura"` stop processing
3. Lines matching `CATEGORIES` set update the current category context
4. `TX_RE` regex captures each transaction: `DD/MM DESCRIÇÃO PAIS R$ VALOR`
5. Extra lines from international purchases (`*** XX,XX EURO`, `equivalente a...`, `Cotação do Dólar...`) are silently ignored — they don't match the regex

The parser is tightly coupled to the BB OUROCARD PDF layout. If the PDF structure changes, adjust `TX_RE`, `CATEGORIES`, and the sentinel strings in `convert()`.

## Key constants

- `CATEGORIES` — set of known section headers in the bill; any unrecognized category header will leave `categoria` blank for subsequent transactions
- `TX_RE` — the central regex; the country code group `([A-Z]{2})` doubles as the city/country boundary delimiter
