"""Converte faturas do Banco do Brasil (PDF) para CSV."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

import pdfplumber

CATEGORIES = {
    "Pagamentos/Créditos",
    "Educação",
    "Saúde",
    "Serviços",
    "Supermercados",
    "Outros lançamentos",
}

# DD/MM  DESCRIÇÃO  PAIS  R$ VALOR
TX_RE = re.compile(
    r"^(\d{2}/\d{2})\s+(.+?)\s+([A-Z]{2})\s+R\$\s+(-?[\d.,]+)$"
)


def parse_value(raw: str) -> float:
    """Converte valores pt-BR para float (ex.: 1.728,47 -> 1728.47)."""
    return float(raw.replace(".", "").replace(",", "."))


def resolve_pdf_path(requested: str) -> Path:
    """Resolve o PDF de entrada; se padrão não existir, usa o mais recente em input/."""
    candidate = Path(requested)
    if candidate.exists():
        return candidate

    if requested == "input/fatura.pdf":
        pdfs = sorted(Path("input").glob("*.pdf"), key=lambda p: p.stat().st_mtime, reverse=True)
        if pdfs:
            return pdfs[0]

    raise FileNotFoundError(f"Arquivo de entrada não encontrado: {candidate}")


def convert(pdf_path: Path, csv_path: Path) -> int:
    """Lê o PDF de fatura e salva lançamentos em CSV.

    Retorna a quantidade de lançamentos exportados.
    """
    rows: list[dict[str, str | float]] = []
    categoria = ""
    in_transactions = False

    with pdfplumber.open(str(pdf_path)) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            for raw_line in text.splitlines():
                line = raw_line.strip()

                if not in_transactions:
                    if "Lançamentos nesta fatura" in line:
                        in_transactions = True
                    continue

                if line.startswith("Total da Fatura"):
                    break

                if line in CATEGORIES:
                    categoria = line
                    continue

                match = TX_RE.match(line)
                if match:
                    data, descricao, pais, valor_raw = match.groups()
                    rows.append(
                        {
                            "data": data,
                            "descricao": descricao.strip(),
                            "pais": pais,
                            "categoria": categoria,
                            "valor": parse_value(valor_raw),
                        }
                    )

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=["data", "descricao", "pais", "categoria", "valor"]
        )
        writer.writeheader()
        writer.writerows(rows)

    return len(rows)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Converte fatura BB em PDF para CSV."
    )
    parser.add_argument(
        "pdf",
        nargs="?",
        default="input/fatura.pdf",
        help="Caminho do arquivo PDF de entrada.",
    )
    parser.add_argument(
        "csv",
        nargs="?",
        default=None,
        help="Caminho do arquivo CSV de saída (padrão: output/<nome_do_pdf>.csv).",
    )
    return parser


def default_csv_path(pdf_path: Path) -> Path:
    return Path("output") / pdf_path.with_suffix(".csv").name


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    pdf_path = resolve_pdf_path(args.pdf)
    csv_path = Path(args.csv) if args.csv else default_csv_path(pdf_path)

    total = convert(pdf_path, csv_path)
    print(f"{total} lançamentos salvos em {csv_path} (origem: {pdf_path})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
