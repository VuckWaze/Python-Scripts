from __future__ import annotations

import argparse
import csv
import re
from dataclasses import dataclass
from pathlib import Path


TAG_PATTERN = re.compile(r"^(_\S+)\s+(.*)$")


@dataclass
class CifRecord:
    source: Path
    values: dict[str, str]

    def get(self, *keys: str, default: str = "?") -> str:
        for key in keys:
            value = self.values.get(key)
            if value not in (None, "", "?"):
                return value
        return default


def parse_cif(path: Path) -> CifRecord:
    values: dict[str, str] = {}
    in_text_block = False
    pending_multiline_key: str | None = None

    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()

        if in_text_block:
            if stripped == ";":
                in_text_block = False
                pending_multiline_key = None
            continue

        if not stripped or stripped.startswith("#"):
            continue

        if pending_multiline_key is not None:
            if stripped.startswith(";"):
                in_text_block = True
                if stripped == ";":
                    continue
                continue
            pending_multiline_key = None

        if stripped.startswith("_"):
            parts = stripped.split(maxsplit=1)
            key = parts[0]

            if len(parts) == 1:
                pending_multiline_key = key
                continue

            value = parts[1].strip()
            if value.startswith(";"):
                in_text_block = True
                pending_multiline_key = key
                if value == ";":
                    continue


            values[key] = unquote(value)
            pending_multiline_key = None
            continue

        if stripped == ";":
            in_text_block = True

    return CifRecord(source=path, values=values)


def unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def format_empirical_formula(record: CifRecord) -> str:
    formula = record.get("_chemical_formula_sum")
    return re.sub(r"\s+", "", formula)


def format_formula_weight(record: CifRecord) -> str:
    return format_decimal(record.get("_chemical_formula_weight"), places=1)


def format_crystal_system(record: CifRecord) -> str:
    return record.get("_symmetry_cell_setting").capitalize()


def format_space_group(record: CifRecord) -> str:
    value = record.get("_symmetry_space_group_name_H-M")
    return re.sub(r"\s+", "", value)


def format_radiation(record: CifRecord) -> str:
    radiation_type = record.get("_diffrn_radiation_type").replace(r"\a", "α")
    wavelength = record.get("_diffrn_radiation_wavelength")
    if radiation_type == "?" or wavelength == "?":
        return "?"
    return f"{radiation_type} (λ = {wavelength} Å)"


def format_two_theta_range(record: CifRecord) -> str:
    theta_min = parse_number(record.get("_diffrn_reflns_theta_min"))
    theta_max = parse_number(record.get("_diffrn_reflns_theta_max"))
    if theta_min is None or theta_max is None:
        return "?"
    return f"{theta_min * 2:.2f} to {theta_max * 2:.2f}"


def format_index_ranges(record: CifRecord) -> str:
    h_min = record.get("_diffrn_reflns_limit_h_min")
    h_max = record.get("_diffrn_reflns_limit_h_max")
    k_min = record.get("_diffrn_reflns_limit_k_min")
    k_max = record.get("_diffrn_reflns_limit_k_max")
    l_min = record.get("_diffrn_reflns_limit_l_min")
    l_max = record.get("_diffrn_reflns_limit_l_max")
    return f"{h_min} ≤ h ≤ {h_max}, {k_min} ≤ k ≤ {k_max}, {l_min} ≤ l ≤ {l_max}"


def format_merging_indices(record: CifRecord) -> str:
    r_int = record.get("_diffrn_reflns_av_R_equivalents")
    r_sigma = record.get("_diffrn_reflns_av_unetI/netI")
    if r_int == "?" and r_sigma == "?":
        return "?"
    return f"Rint = {format_decimal(r_int, places=4)}, Rσ = {format_decimal(r_sigma, places=4)}"


def format_constraint_restraint_parameter(record: CifRecord) -> str:
    constraints = record.get("_refine_ls_number_constraints")
    restraints = record.get("_refine_ls_number_restraints")
    parameters = record.get("_refine_ls_number_parameters")
    return f"{constraints}/ {restraints}/ {parameters}"


def format_goodness(record: CifRecord, key: str) -> str:
    return format_decimal(record.get(key), places=2)


def format_final_r(record: CifRecord, r_key: str, wr_key: str) -> str:
    r_value = format_decimal(record.get(r_key), places=4)
    wr_value = format_decimal(record.get(wr_key), places=4)
    return f"R1 = {r_value}, wR2 = {wr_value}"


def format_peak_hole(record: CifRecord) -> str:
    peak = record.get("_refine_diff_density_max")
    hole = record.get("_refine_diff_density_min")
    return f"{peak}/{hole}"


def format_decimal(value: str, places: int) -> str:
    number = parse_number(value)
    if number is None:
        return value
    return f"{number:.{places}f}"


def parse_number(value: str) -> float | None:
    match = re.match(r"^\s*([+-]?\d+(?:\.\d+)?)", value)
    if not match:
        return None
    try:
        return float(match.group(1))
    except ValueError:
        return None


def approximately_equal(left: float | None, right: float | None, tolerance: float = 1e-6) -> bool:
    if left is None or right is None:
        return False
    return abs(left - right) <= tolerance


def independent_cell_parameters(record: CifRecord) -> list[str]:
    a = parse_number(record.get("_cell_length_a"))
    b = parse_number(record.get("_cell_length_b"))
    c = parse_number(record.get("_cell_length_c"))
    alpha = parse_number(record.get("_cell_angle_alpha"))
    beta = parse_number(record.get("_cell_angle_beta"))
    gamma = parse_number(record.get("_cell_angle_gamma"))

    if (
        approximately_equal(a, b)
        and approximately_equal(b, c)
        and approximately_equal(alpha, 90.0)
        and approximately_equal(beta, 90.0)
        and approximately_equal(gamma, 90.0)
    ):
        return ["a"]

    if (
        approximately_equal(a, b)
        and approximately_equal(alpha, 90.0)
        and approximately_equal(beta, 90.0)
        and approximately_equal(gamma, 90.0)
    ):
        return ["a", "c"]

    if (
        approximately_equal(a, b)
        and approximately_equal(alpha, 90.0)
        and approximately_equal(beta, 90.0)
        and approximately_equal(gamma, 120.0)
    ):
        return ["a", "c"]

    if (
        approximately_equal(a, b)
        and approximately_equal(b, c)
        and approximately_equal(alpha, beta)
        and approximately_equal(beta, gamma)
    ):
        return ["a", "alpha"]

    if (
        approximately_equal(alpha, 90.0)
        and approximately_equal(gamma, 90.0)
        and not approximately_equal(beta, 90.0)
    ):
        return ["a", "b", "c", "beta"]

    if (
        approximately_equal(alpha, 90.0)
        and approximately_equal(beta, 90.0)
        and approximately_equal(gamma, 90.0)
    ):
        return ["a", "b", "c"]

    return ["a", "b", "c", "alpha", "beta", "gamma"]


def cell_parameter_label(parameter: str) -> str:
    labels = {
        "a": "   a (Å)",
        "b": "   b (Å)",
        "c": "   c (Å)",
        "alpha": "   α (°)",
        "beta": "   β (°)",
        "gamma": "   γ (°)",
    }
    return labels[parameter]


def cell_parameter_value(record: CifRecord, parameter: str) -> str:
    tags = {
        "a": "_cell_length_a",
        "b": "_cell_length_b",
        "c": "_cell_length_c",
        "alpha": "_cell_angle_alpha",
        "beta": "_cell_angle_beta",
        "gamma": "_cell_angle_gamma",
    }
    return record.get(tags[parameter])


def unit_cell_rows(records: list[CifRecord]) -> list[list[str]]:
    parameter_order = ["a", "b", "c", "alpha", "beta", "gamma"]
    present_parameters: list[str] = []

    for parameter in parameter_order:
        if any(parameter in independent_cell_parameters(record) for record in records):
            present_parameters.append(parameter)

    rows = [["Unit cell dimension", *("" for _ in records)]]
    rows.extend(
        [cell_parameter_label(parameter), *(cell_parameter_value(record, parameter) for record in records)]
        for parameter in present_parameters
    )
    return rows


def build_rows(records: list[CifRecord]) -> list[list[str]]:
    formulas = [format_empirical_formula(record) for record in records]
    rows: list[list[str]] = [
        [f"Table 1: SCXRD refinement results for {', '.join(formulas)}"],
        ["Empirical formula", *formulas],
        ["Formula weight (g·mol⁻¹)", *(format_formula_weight(record) for record in records)],
        [
            "Temperature (K)",
            *(record.get("_cell_measurement_temperature", "_diffrn_ambient_temperature") for record in records),
        ],
        ["Crystal system", *(format_crystal_system(record) for record in records)],
        ["Space group", *(format_space_group(record) for record in records)],
        ["Volume (Å^3)", *(record.get("_cell_volume") for record in records)],
        ["Z", *(record.get("_cell_formula_units_Z") for record in records)],
        ["ρ_calc (g/cm^3)", *(record.get("_exptl_crystal_density_diffrn") for record in records)],
        ["μ (mm^-1)", *(record.get("_exptl_absorpt_coefficient_mu") for record in records)],
        ["F(000)", *(record.get("_exptl_crystal_F_000") for record in records)],
        ["Radiation", *(format_radiation(record) for record in records)],
        ["2θ range, data collection (°)", *(format_two_theta_range(record) for record in records)],
        ["Index ranges", *(format_index_ranges(record) for record in records)],
        ["Reflections collected", *(record.get("_diffrn_reflns_number") for record in records)],
        ["Ind. reflections [all data]", *(record.get("_reflns_number_total") for record in records)],
        ["Ind. reflections [I ≥ 3σ (I)]", *(record.get("_reflns_number_gt") for record in records)],
        ["Merging R indices", *(format_merging_indices(record) for record in records)],
        [
            "Constraint/ restraint/ parameter",
            *(format_constraint_restraint_parameter(record) for record in records),
        ],
        [
            "Goodness-of-fit [all data]",
            *(format_goodness(record, "_refine_ls_goodness_of_fit_ref") for record in records),
        ],
        [
            "Goodness-of-fit [I ≥ 3σ (I)]",
            *(format_goodness(record, "_refine_ls_goodness_of_fit_gt") for record in records),
        ],
        [
            "Final R indexes [I ≥ 3σ (I)]",
            *(format_final_r(record, "_refine_ls_R_factor_gt", "_refine_ls_wR_factor_gt") for record in records),
        ],
        [
            "Final R indexes [all data]",
            *(format_final_r(record, "_refine_ls_R_factor_all", "_refine_ls_wR_factor_ref") for record in records),
        ],
        ["Largest diff. peak/hole (e·Å^-3)", *(format_peak_hole(record) for record in records)],
    ]
    rows[6:6] = unit_cell_rows(records)
    return rows


def write_table(rows: list[list[str]], output_path: Path | None) -> None:
    if output_path is None:
        writer = csv.writer(__import__("sys").stdout, delimiter=";", lineterminator="\n")
        writer.writerows(rows)
        return

    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter=";", lineterminator="\n")
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate an SCXRD TSV summary table from CIF files.")
    parser.add_argument("cif_files", nargs="+", help="Input CIF files.")
    parser.add_argument("-o", "--output", help="Optional output TSV path.")
    args = parser.parse_args()


    records = [parse_cif(Path(path)) for path in args.cif_files]
    rows = build_rows(records)
    output_path = Path(args.output) if args.output else None
    write_table(rows, output_path)


if __name__ == "__main__":
    main()