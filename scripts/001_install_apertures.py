import os
import numpy as np
import xtrack as xt

from helpers.helpers import (
    add_bounding_apertures,
    install_apertures,
    install_sr_masks,
)

############################################################
# Aperture model data
############################################################
INNER_BPIPE_RADIUS_IP = 0.010
INNER_BPIPE_RADIUS_QC1 = 0.015
INNER_BPIPE_RADIUS_QC2 = 0.025
BPIPE_RADIUS = 0.030

NEEDS_APERTURE = [
    "Cavity",
    "Multipole",
    "ThickSliceQuadrupole",
    "ThickSliceRBend",
    "ThickSliceSextupole",
    "ThinSliceQuadrupoleEntry",
    "ThinSliceQuadrupoleExit",
    "ThinSliceRBendEntry",
    "ThinSliceRBendExit",
    "ThinSliceSextupoleEntry",
    "ThinSliceSextupoleExit",
]

# Interaction point
ip_aper = xt.LimitEllipse(
    a=INNER_BPIPE_RADIUS_IP,
    b=INNER_BPIPE_RADIUS_IP,
)
# Final focus quadrupoles
qc2_aper = xt.LimitEllipse(
    a=INNER_BPIPE_RADIUS_QC2,
    b=INNER_BPIPE_RADIUS_QC2,
)
qc1_aper = xt.LimitEllipse(
    a=INNER_BPIPE_RADIUS_QC1,
    b=INNER_BPIPE_RADIUS_QC1,
)
# Beam pipe
bpipe_aper = xt.LimitEllipse(
    a=BPIPE_RADIUS,
    b=BPIPE_RADIUS,
)
# SR masks
tcrm_c1_aper = xt.LimitRect(
    min_x=-0.007,
    max_x=0.007,
    min_y=-0.013,
    max_y=0.013,
)
tcrm_c2_aper = xt.LimitEllipse(
    a=0.015,
    b=0.015,
)

############################################################
# Load lattice
############################################################
lattices_dir = os.path.abspath("../lattices")
env = xt.load(os.path.join(lattices_dir, "000_fccee_z_sliced.json"))
line = env.lines['fccee_p_ring']
tab = line.get_table()

############################################################
# Elements
############################################################
ip_names = ["ipa.1", "ipd.1", "ipg.1", "ipj.1"]

qc1_names = tab.rows[".*qc1.*"].name
qc2_names = tab.rows[".*qc2.*"].name

############################################################
# Aperture installation
############################################################
idx_aper = []
aper_dict = {}

for idx, (nn, ee) in enumerate(zip(tab.name, tab.element_type)):
    if ee in NEEDS_APERTURE or nn in ip_names:
        if nn in ip_names:
            add_bounding_apertures(nn, idx, ip_aper, aper_dict, idx_aper)
            continue
        if nn in qc1_names:
            add_bounding_apertures(nn, idx, qc1_aper, aper_dict, idx_aper)
            continue
        if nn in qc2_names:
            add_bounding_apertures(nn, idx, qc2_aper, aper_dict, idx_aper)
            continue

        add_bounding_apertures(nn, idx, bpipe_aper, aper_dict, idx_aper)

install_apertures(line, idx_aper, aper_dict)

tab = line.get_table()
install_sr_masks(
    line,
    tab,
    pattern=r"qc1l1\.\d+_exit",
    aper=tcrm_c1_aper,
    prefix="tcrm.c1",
    at_pos=0.42,
)
install_sr_masks(
    line,
    tab,
    pattern=r"qc1l3\.\d+_entry",
    aper=tcrm_c2_aper,
    prefix="tcrm.c2",
    at_pos=-0.03,
)

############################################################
# Aperture check
############################################################
tab = line.get_table()

for ii, (nn, ee) in enumerate(zip(tab.name, tab.element_type)):
    if ee in NEEDS_APERTURE:
        name_before = tab.name[ii - 1]
        name_after = tab.name[ii + 1]

        assert name_before == nn + "_aper_entry"
        assert isinstance(line[name_before], (xt.LimitEllipse, xt.LimitRect))

        assert name_after == nn + "_aper_exit"
        assert isinstance(line[name_after], (xt.LimitEllipse, xt.LimitRect))

############################################################
# Save
############################################################
env.to_json(lattices_dir + '/001_fccee_z_sliced_apertures.json')

############################################################
# (Optional) Plot
############################################################
# import matplotlib.pyplot as plt
# s_aper = tab.rows[(tab.element_type == 'LimitEllipse')].s
#
# aper_x, aper_y = [], []
# for nn, ee in zip(tab.name, tab.element_type):
#     if ee == 'LimitEllipse':
#         aper_x.append(line[nn].a)
#         aper_y.append(line[nn].b)
#
# aper_x = np.array(aper_x)
# aper_y = np.array(aper_y)
#
# plt.plot(s_aper, aper_x)
# plt.scatter(s_aper, aper_x)
# plt.plot(s_aper, -aper_x)
# plt.scatter(s_aper, -aper_x)
# plt.show()
#
# plt.plot(s_aper, aper_y)
# plt.scatter(s_aper, aper_y)
# plt.plot(s_aper, -aper_y)
# plt.scatter(s_aper, -aper_y)
# plt.show()