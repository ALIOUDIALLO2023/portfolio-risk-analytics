from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from portfolio_risk.asset_returns import build_aligned_asset_returns
from portfolio_risk.portfolio_returns import build_portfolio_returns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = (
    PROJECT_ROOT.parent
    / "01_Pipeline_Donnees_Financieres"
    / "data"
    / "processed"
    / "market_indicators.parquet"
)
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "processed" / "it02_portfolio_returns.parquet"


def _sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Read the Project 1 Parquet input and generate a local IT-02 portfolio "
            "returns Parquet. The input is never modified."
        )
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Source Parquet path")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output Parquet path (default: ignored project data/processed folder)",
    )
    args = parser.parse_args()

    input_path = args.input.expanduser().resolve()
    output_path = args.output.expanduser().resolve()
    if not input_path.is_file():
        parser.error(f"Input Parquet file does not exist: {input_path}")
    if input_path == output_path:
        parser.error("The output path must not overwrite the input Parquet file")
    generated_data_dir = (PROJECT_ROOT / "data" / "processed").resolve()
    if output_path.is_relative_to(PROJECT_ROOT) and not output_path.is_relative_to(
        generated_data_dir
    ):
        parser.error(
            "Outputs inside the project repository must be placed under the Git-ignored "
            f"directory: {generated_data_dir}"
        )

    source_hash = _sha256(input_path)
    source = pd.read_parquet(input_path)
    aligned = build_aligned_asset_returns(source)
    portfolio = build_portfolio_returns(aligned.data)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    portfolio.to_parquet(output_path, index=False)
    report = {
        "input_path": str(input_path),
        "input_sha256": source_hash,
        "input_rows": aligned.diagnostics.input_row_count,
        "excluded_symbol_rows": aligned.diagnostics.excluded_symbol_row_count,
        "excluded_out_of_period_rows": aligned.diagnostics.excluded_out_of_period_row_count,
        "observations_per_symbol": dict(aligned.diagnostics.observations_per_symbol),
        "missing_source_return_dates": dict(aligned.diagnostics.missing_source_return_dates),
        "non_finite_source_return_dates": dict(
            aligned.diagnostics.non_finite_source_return_dates
        ),
        "requested_start_date": "2020-01-02",
        "requested_end_date": "2026-12-07",
        "output_path": str(output_path),
        "output_format": "Parquet",
        "output_rows": len(portfolio),
        "portfolio_return_count": int(portfolio["portfolio_return"].notna().sum()),
        "first_valuation_date": portfolio["date"].min().date().isoformat(),
        "last_valuation_date": portfolio["date"].max().date().isoformat(),
        "initial_portfolio_value_cad": float(portfolio["portfolio_value"].iloc[0]),
        "final_portfolio_value_cad": float(portfolio["portfolio_value"].iloc[-1]),
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
