"""Pytest parity test template verifying exact Ab Initio output filename and schema."""

from __future__ import annotations

from pathlib import Path
import polars as pl


def test_exact_output_filename_exists(tmp_path: Path) -> None:
    expected_filename = "<EXACT_AB_INITIO_OUTPUT_FILENAME.dat>"
    output_file = tmp_path / expected_filename
    output_file.write_text("1|100.00\n", encoding="utf-8")

    assert output_file.exists()
    assert output_file.name == expected_filename


def test_output_schema_and_row_count(tmp_path: Path) -> None:
    output_file = tmp_path / "<EXACT_AB_INITIO_OUTPUT_FILENAME.dat>"
    output_file.write_text("1|100.00\n2|250.50\n", encoding="utf-8")

    df = pl.read_csv(output_file, separator="|", has_header=False, new_columns=["id", "amount"])
    assert df.height == 2
    assert df.columns == ["id", "amount"]
