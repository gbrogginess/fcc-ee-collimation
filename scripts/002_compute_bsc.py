import os
import yaml
import numpy as np
import xtrack as xt

from helpers.helpers import aperture_profile

############################################################
# Constants
############################################################
with open('../reference_parameters.yaml') as f:
    ref_parameters = yaml.safe_load(f)

GEMITT_X = ref_parameters['GEMITT_X']
GEMITT_Y = ref_parameters['GEMITT_Y']

############################################################
# Tolerances
############################################################
MAX_CLOSED_ORBIT_DISTORTION = 250E-6
BETA_BEATING = 0.20
DX_PAR = 0.0

############################################################
# Load lattice with apertures
############################################################
lattices_dir = os.path.abspath("../lattices")
env = xt.load(os.path.join(lattices_dir, "001_fccee_z_sliced_apertures.json"))
line = env.lines['fccee_p_ring']
tab = line.get_table()

############################################################
# Twiss 
############################################################
tw = line.twiss4d()

############################################################
# Get aperture profiles
############################################################
s_aper = tab.rows[(tab.element_type == 'LimitEllipse') | (tab.element_type == 'LimitRect')].s
aper_names = tab.rows[(tab.element_type == 'LimitEllipse') | (tab.element_type == 'LimitRect')].name
aper_x, aper_y = aperture_profile(line)

############################################################
# Build aperture table
############################################################
tab_sigmas = tw.get_beam_covariance(gemitt_x=GEMITT_X, gemitt_y=GEMITT_Y)

aper_names_set = set(aper_names)
mask = np.array([nn in aper_names_set for nn in tab.name], dtype=bool)
tab_sigmas_aper = tab_sigmas.rows[mask]

aperture_table = xt.TwissTable({
    'name': tab_sigmas_aper.name,
    's': tab_sigmas_aper.s,
    'aper_x': aper_x,
    'aper_y': aper_y,
    'sigma_x': tab_sigmas_aper.sigma_x,
    'sigma_y': tab_sigmas_aper.sigma_y,
    'norm_aper_x': aper_x / tab_sigmas_aper.sigma_x,
    'norm_aper_y': aper_y / tab_sigmas_aper.sigma_y
})

aperture_table['bsc_x'] = (aperture_table.aper_x - MAX_CLOSED_ORBIT_DISTORTION) / (np.sqrt(1+BETA_BEATING) * aperture_table.sigma_x)
aperture_table['bsc_y'] = (aperture_table.aper_y - MAX_CLOSED_ORBIT_DISTORTION) / (np.sqrt(1+BETA_BEATING) * aperture_table.sigma_y)

aperture_table['min_bsc_x'] = min(aperture_table['bsc_x'])
aperture_table['min_bsc_y'] = min(aperture_table['bsc_y'])

at_element_x = aperture_table.rows[aperture_table.bsc_x == aperture_table.min_bsc_x].name[0]
at_element_y = aperture_table.rows[aperture_table.bsc_y == aperture_table.min_bsc_y].name[0]

aperture_table['at_element_x'] = at_element_x
aperture_table['at_element_y'] = at_element_y

print(f"\nMin. BSC (H plane): {aperture_table.min_bsc_x:7.2f}σ found at {at_element_x}\n")
print(f"Min. BSC (V plane): {aperture_table.min_bsc_y:7.2f}σ found at {at_element_y}\n")

ref_parameters['min_bsc'] = {
    'values': [float(aperture_table.min_bsc_x), float(aperture_table.min_bsc_y)],
    'at_element': [at_element_x, at_element_y]
}

with open('../reference_parameters.yaml', 'w') as f:
    yaml.dump(ref_parameters, f)