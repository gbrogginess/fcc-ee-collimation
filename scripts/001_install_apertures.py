import os
import xtrack as xt
import numpy as np
import helpers
import matplotlib.pyplot as plt

InnerBpipeRadiusIP      = 0.010
InnerBpipeRadiusQC1     = 0.015
InnerBpipeRadiusQC2     = 0.025
BpipeRadius             = 0.030

needs_aperture = ['Cavity', 'Multipole',
                  'ThickSliceQuadrupole', 'ThickSliceRBend', 'ThickSliceSextupole',
                  'ThinSliceQuadrupoleEntry', 'ThinSliceQuadrupoleExit',
                  'ThinSliceRBendEntry', 'ThinSliceRBendExit',
                  'ThinSliceSextupoleEntry', 'ThinSliceSextupoleExit']

ip_names       = ['ipa.1', 'ipd.1', 'ipg.1', 'ipj.1']

lattices_dir = os.path.abspath('../lattices')

line = xt.Line.from_json(lattices_dir + '/000_fccee_z_sliced.json')
tab = line.get_table()

qc1_names = tab.rows['qc1.*'].name
qc2_names = tab.rows['qc2.*'].name

bpipe_aper = xt.LimitEllipse(a=BpipeRadius, b=BpipeRadius)
qc2_aper = xt.LimitEllipse(a=InnerBpipeRadiusQC2, b=InnerBpipeRadiusQC2)
qc1_aper = xt.LimitEllipse(a=InnerBpipeRadiusQC1, b=InnerBpipeRadiusQC1)
ip_aper = xt.LimitEllipse(a=InnerBpipeRadiusIP, b=InnerBpipeRadiusIP)

# SR masks
tcrm_c1_aper = xt.LimitRect(min_x=-0.007, max_x=0.007, min_y=-0.013, max_y=0.013)
tcrm_c2_aper = xt.LimitEllipse(a=0.015, b=0.015)

idx_aper = []
aper_dict = {}
for idx, (nn, ee) in enumerate(zip(tab.name, tab.element_type)):
    if ee in needs_aperture or nn in ip_names:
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

# Install SR masks
tab = line.get_table()
install_sr_masks(
    line, tab,
    pattern='qc1l1.*..9..4_aper_exit',
    aper=tcrm_c1_aper,
    prefix='tcrm.c1',
    at_pos=0.42
)
install_sr_masks(
    line, tab,
    pattern='qc1l3.*..0..0_aper_entry',
    aper=tcrm_c2_aper,
    prefix='tcrm.c2',
    at_pos=-0.03
)

aper_check = line.check_aperture()