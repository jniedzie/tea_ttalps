from Sample import Sample, SampleType
from Histogram import Histogram, Histogram2D
from HistogramNormalizer import NormalizationType
from ttalps_cross_sections import get_cross_sections, get_theory_cross_section
from ttalps_nuicances_config import get_correlated_nuisances, get_uncorrelated_nuisances, symmetric_nuisances
from TTAlpsABCDConfigHelper import TTAlpsABCDConfigHelper
import ttalps_abcd_config as abcd_config
import os

years = abcd_config.years
year = years[0]
year_str = ""
for year_ in years:
  year_str += year_
cross_sections = get_cross_sections(year)
category = abcd_config.category

username = os.getenv("USER")
base_path = f"/data/dust/user/jniedzie/ttalps_cms/"
combine_path = "/afs/desy.de/user/j/jniedzie/combine/CMSSW_14_1_0_pre4/src/"
base_output_path = "/afs/desy.de/user/j/jniedzie/tea_ttalps"
if username == "lrygaard":
  base_path = f"/data/dust/user/lrygaard/ttalps_cms/"
  combine_path = "/afs/desy.de/user/l/lrygaard/Combine/CMSSW_14_1_0_pre4/src/"
  base_output_path = "/afs/desy.de/user/l/lrygaard/TTALP/tea_ttalps"

hist_path = "histograms"

# SR dimuon cuts applied
signal_hist_path = (
    f"{hist_path}"
    f"{abcd_config.signal_skim[1]}{abcd_config.signal_skim[2]}"
)

background_hist_path = (
    f"{hist_path}"
    f"{abcd_config.background_skim[1]}{abcd_config.background_skim[2]}"
)

# to print rates and uncertainty:
use_combined_limits = True

run_signal_injection = abcd_config.run_signal_injection

theory_cross_section = False

extra_str = ""
if theory_cross_section:
  extra_str += "_theoryCrossSection"
datacards_output_path = f"{base_output_path}/limits/limits_{year_str}/datacards{extra_str}_{abcd_config.do_region}/"
plots_output_path = f"{base_output_path}/limits/limits_{year_str}/plots{extra_str}/"

results_output_path = f"{base_output_path}/limits/limits_{year_str}/results{extra_str}_{abcd_config.do_region}/"

# If True, poisson error on empty bins (1.84) will be added to data histograms
add_uncertainties_on_zero = False

luminosity = abcd_config.luminosity_sum

do_data = abcd_config.do_data
blinded_region_A = abcd_config.blinded_region_A
do_abcd = True
use_abcd_prediction = True  # if False, it will use the actual number of events in the signal bin
include_shapes = True

if do_abcd:
  include_shapes = False  # currently not supported for ABCD

skip_combine = False

# Sample(
  #     name="data_obs",
  #     file_path=f"{base_path}/histograms/data.root",
  #     type=SampleType.data,
  # ),


config_helper = TTAlpsABCDConfigHelper(
    years,
    abcd_config.background_skim,
    abcd_config.category,
    base_path,
    background_hist_path,
    abcd_config.signal_skim,
    signal_hist_path,
)

signal_samples, signals = config_helper.get_signal_samples(theory_cross_section)

if not abcd_config.do_data:
  background_samples, backgrounds = config_helper.get_background_samples()
else:
  background_samples, backgrounds = config_helper.get_data_samples(abcd_config.data_paths)
samples = signal_samples + background_samples

if not do_abcd:
  # Use this 1D hisogram to calculate limits using shapes and MC backgrounds
  variable = "LxySignificance"
  # variable = "Lxy"

  histogram = Histogram(
      name=f"{abcd_config.collection}{abcd_config.category}_{variable}",
      norm_type=NormalizationType.to_lumi,
      x_max=140,
      rebin=5
  )
else:
  # Use this 2D histogram to calculate limits with cut-and-count and optionally ABCD background prediction
  abcd_point = abcd_config.abcd_point
  rebin_2D = abcd_config.rebin_2D
  histogram = abcd_config.histogram
  signal_bin = abcd_config.signal_bin
  exclude_backgrounds_for_years = abcd_config.exclude_backgrounds_for_years

nuisances_correlated = get_correlated_nuisances(year_str, abcd_config.category)
dimuonSFs = True if not "noDimuonEff" in abcd_config.signal_skim[2] else False
nuisances_uncorrelated = get_uncorrelated_nuisances(years, category, dimuonSFs)
nuisances = {**nuisances_correlated, **nuisances_uncorrelated}
