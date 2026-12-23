import re

# Generator-level filter efficiencies for the tt+ALP signal samples (dimensionless), per year.
#
#   gen_efficiencies[<year>][<mass point>] = filter efficiency
#
#   <year>:       a tea year ("2017", "2022preEE", ...) or a plain year ("2022", covers 2022preEE and 2022postEE).
#                 Lookup order: exact year, then plain year.
#   <mass point>: "mAlp-<m>GeV_ctau-<ctau>mm"; sample paths (e.g. "signals2017_new/tta_mAlp-0p35GeV_ctau-1e4mm")
#                 are reduced to this key for the lookup.
#
# To add a year, add a table "<year>": {...} with one entry per mass point and a line saying where the numbers
# come from. A signal sample whose year or mass point is not listed raises an error, so no sample runs with 1 unnoticed.

gen_efficiencies = {
  # Source: McM generator_parameters of the 2017 UL wmLHEGEN requests (values entered by the requester),
  # read with mcm_filter_efficiency.py on 2026-12-23.
  "2017": {
    "mAlp-0p35GeV_ctau-1e-2mm": 0.9818,  # EXO-RunIISummer20UL17wmLHEGEN-08284
    "mAlp-2GeV_ctau-1e-2mm":    0.9838,  # EXO-RunIISummer20UL17wmLHEGEN-08285
    "mAlp-7GeV_ctau-1e-2mm":    0.9886,  # EXO-RunIISummer20UL17wmLHEGEN-08286
    "mAlp-12GeV_ctau-1e-2mm":   0.9934,  # EXO-RunIISummer20UL17wmLHEGEN-08287
    "mAlp-30GeV_ctau-1e-2mm":   0.9966,  # EXO-RunIISummer20UL17wmLHEGEN-08288
    "mAlp-60GeV_ctau-1e-2mm":   0.9994,  # EXO-RunIISummer20UL17wmLHEGEN-08289

    "mAlp-0p35GeV_ctau-1e-1mm": 0.9818,  # EXO-RunIISummer20UL17wmLHEGEN-08290
    "mAlp-2GeV_ctau-1e-1mm":    0.9838,  # EXO-RunIISummer20UL17wmLHEGEN-08291
    "mAlp-7GeV_ctau-1e-1mm":    0.9886,  # EXO-RunIISummer20UL17wmLHEGEN-08292
    "mAlp-12GeV_ctau-1e-1mm":   0.9934,  # EXO-RunIISummer20UL17wmLHEGEN-08293
    "mAlp-30GeV_ctau-1e-1mm":   0.9966,  # EXO-RunIISummer20UL17wmLHEGEN-08294
    "mAlp-60GeV_ctau-1e-1mm":   0.9994,  # EXO-RunIISummer20UL17wmLHEGEN-08295

    "mAlp-2GeV_ctau-1e0mm":     0.9838,  # EXO-RunIISummer20UL17wmLHEGEN-08014
    "mAlp-7GeV_ctau-1e0mm":     0.9878,  # EXO-RunIISummer20UL17wmLHEGEN-08015
    "mAlp-12GeV_ctau-1e0mm":    0.9912,  # EXO-RunIISummer20UL17wmLHEGEN-08016
    "mAlp-30GeV_ctau-1e0mm":    0.9966,  # EXO-RunIISummer20UL17wmLHEGEN-08017
    "mAlp-60GeV_ctau-1e0mm":    0.9992,  # EXO-RunIISummer20UL17wmLHEGEN-08018

    "mAlp-7GeV_ctau-1e1mm":     0.9878,  # EXO-RunIISummer20UL17wmLHEGEN-08020
    "mAlp-30GeV_ctau-1e1mm":    0.9966,  # EXO-RunIISummer20UL17wmLHEGEN-08022
    "mAlp-60GeV_ctau-1e1mm":    0.9992,  # EXO-RunIISummer20UL17wmLHEGEN-08023

    "mAlp-7GeV_ctau-1e2mm":     0.9568,  # EXO-RunIISummer20UL17wmLHEGEN-08024

    "mAlp-7GeV_ctau-1e3mm":     0.7220,  # EXO-RunIISummer20UL17wmLHEGEN-08025

    "mAlp-0p35GeV_ctau-1e4mm":  0.5270,  # EXO-RunIISummer20UL17wmLHEGEN-08026
    "mAlp-2GeV_ctau-1e4mm":     0.5558,  # EXO-RunIISummer20UL17wmLHEGEN-08027
    "mAlp-7GeV_ctau-1e4mm":     0.5796,  # EXO-RunIISummer20UL17wmLHEGEN-08028
    "mAlp-12GeV_ctau-1e4mm":    0.5890,  # EXO-RunIISummer20UL17wmLHEGEN-08029
    "mAlp-30GeV_ctau-1e4mm":    0.6242,  # EXO-RunIISummer20UL17wmLHEGEN-08030
    "mAlp-60GeV_ctau-1e4mm":    0.6680,  # EXO-RunIISummer20UL17wmLHEGEN-08031

    "mAlp-0p35GeV_ctau-1e5mm":  0.5244,  # EXO-RunIISummer20UL17wmLHEGEN-08032
    "mAlp-2GeV_ctau-1e5mm":     0.5488,  # EXO-RunIISummer20UL17wmLHEGEN-08033
    "mAlp-7GeV_ctau-1e5mm":     0.5470,  # EXO-RunIISummer20UL17wmLHEGEN-08034
    "mAlp-12GeV_ctau-1e5mm":    0.5482,  # EXO-RunIISummer20UL17wmLHEGEN-08035
    "mAlp-30GeV_ctau-1e5mm":    0.5444,  # EXO-RunIISummer20UL17wmLHEGEN-08036
    "mAlp-60GeV_ctau-1e5mm":    0.5574,  # EXO-RunIISummer20UL17wmLHEGEN-08037
  },
}

_mass_point_pattern = re.compile(r"mAlp-[0-9p]+GeV_ctau-[0-9e\-p]+mm")
_plain_year_pattern = re.compile(r"(20\d\d)")


def get_mass_point(sample_path):
  """'signals2017_new/tta_mAlp-0p35GeV_ctau-1e4mm' -> 'mAlp-0p35GeV_ctau-1e4mm'; None if not a signal point."""
  match = _mass_point_pattern.search(sample_path)
  return match.group(0) if match else None


def _years_to_try(year):
  """'2022preEE' -> ['2022preEE', '2022']; '2017' -> ['2017']."""
  years = [str(year)]
  plain = _plain_year_pattern.match(str(year))
  if plain and plain.group(1) != str(year):
    years.append(plain.group(1))
  return years


def get_gen_efficiency(sample_path, year):
  """Filter efficiency for a sample in a given year: 1 for data and backgrounds; signal points must be listed."""
  mass_point = get_mass_point(sample_path)
  if mass_point is None:
    if "tta" in sample_path:
      raise ValueError(f"Could not read the ALP mass point from signal sample {sample_path}")
    return 1.0  # data or background
  for table in _years_to_try(year):
    if mass_point in gen_efficiencies.get(table, {}):
      return gen_efficiencies[table][mass_point]
  raise ValueError(f"No gen efficiency defined for {mass_point} in year {year} (sample {sample_path}); "
                   f"tables available: {list(gen_efficiencies)}")