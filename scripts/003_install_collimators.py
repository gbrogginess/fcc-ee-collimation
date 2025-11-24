import os
import yaml
import numpy as np
import xtrack as xt

############################################################
# Constants
############################################################
PF_COLL_NAMES = ['tcp.h.b1', 'tcs.h1.b1', 'tcs.h2.b1', 'tcp.v.b1', 'tcs.v1.b1', 'tcs.v2.b1', 'tcp.hp.b1', 'tcs.hp1.b1', 'tcs.hp2.b1']

NSIGMA_TCPH = 10.5
NSIGMA_TCSH = 11.5
ELEMENT_REF_TCPH = 'qrfr4.2_exit'
ELEMENT_REF_TCSH1 = 'qrfr6.2_entry'
ELEMENT_REF_TCSH2 = 'qrfr5.2_exit'

NSIGMA_TCPV = 40
NSIGMA_TCSV = 55
ELEMENT_REF_TCPV = 'qrdr4.2_exit'
ELEMENT_REF_TCSV1 = 'qrdr5.2_exit'
ELEMENT_REF_TCSV2 = 'qi3.2_exit'

NSIGMA_TCPHP = 18
NSIGMA_TCSHP = 28
ELEMENT_REF_TCPHP = 'qi2.2_exit'
# Secondary off-momentum collimators hard-coded for now
# TODO: improve this
S_TCS_HP1 = 34584.32 # m
S_TCS_HP2 = 34917.65 # m

SR_COLL_PREFIX = ['tcr.h.c2', 'tcr.v.c2', 'tcr.h2.c0', 'tcr.h.c0', 'tcr.v.c0', 'tcr.h.wl']

S_MARGIN = 0.5 # m

R_BEAMPIPE = 0.03 # m

############################################################
# Load lattice with apertures
############################################################
lattices_dir = os.path.abspath("../lattices")
env = xt.load(os.path.join(lattices_dir, "001_fccee_z_sliced_apertures.json"))
line = env.lines['fccee_p_ring']
tab = line.get_table()

############################################################
# Install PF collimators
############################################################
aper = xt.LimitEllipse(a=R_BEAMPIPE, b=R_BEAMPIPE)

for coll in PF_COLL_NAMES:
    env.new(coll, xt.Marker)
    env.new(coll + '_aper', xt.LimitEllipse, a=R_BEAMPIPE, b=R_BEAMPIPE)

line.insert([
    env.place('tcp.h.b1', at=S_MARGIN, from_=ELEMENT_REF_TCPH),
    env.place('tcp.h.b1_aper', at=S_MARGIN, from_=ELEMENT_REF_TCPH),
    env.place('tcs.h1.b1', at=S_MARGIN, from_=ELEMENT_REF_TCSH1),
    env.place('tcs.h1.b1_aper', at=S_MARGIN, from_=ELEMENT_REF_TCSH1),
    env.place('tcs.h2.b1', at=S_MARGIN, from_=ELEMENT_REF_TCSH2),
    env.place('tcs.h2.b1_aper', at=S_MARGIN, from_=ELEMENT_REF_TCSH2),
    env.place('tcp.v.b1', at=S_MARGIN, from_=ELEMENT_REF_TCPV),
    env.place('tcp.v.b1_aper', at=S_MARGIN, from_=ELEMENT_REF_TCPV),
    env.place('tcs.v1.b1', at=S_MARGIN, from_=ELEMENT_REF_TCSV1),
    env.place('tcs.v1.b1_aper', at=S_MARGIN, from_=ELEMENT_REF_TCSV1),
    env.place('tcs.v2.b1', at=S_MARGIN, from_=ELEMENT_REF_TCSV2),
    env.place('tcs.v2.b1_aper', at=S_MARGIN, from_=ELEMENT_REF_TCSV2),
    env.place('tcp.hp.b1', at=S_MARGIN, from_=ELEMENT_REF_TCPHP),
    env.place('tcp.hp.b1_aper', at=S_MARGIN, from_=ELEMENT_REF_TCPHP),
    env.place('tcs.hp1.b1', at=S_TCS_HP1),
    env.place('tcs.hp1.b1_aper', at=S_TCS_HP1),
    env.place('tcs.hp2.b1', at=S_TCS_HP2),
    env.place('tcs.hp2.b1_aper', at=S_TCS_HP2)
])

############################################################
# Check TCP-to-TCS phase advance
############################################################
tw = line.twiss4d()
print('\n')
print('############################################################')
print('# Secondary horizontal betatron collimators')
print('############################################################')
print(f'Δμx TCS.H1.B1 (deg): {np.rad2deg((tw["mux", "tcs.h1.b1"] - tw["mux", "tcp.h.b1"])*2*np.pi):7.2f} (ideal {np.rad2deg(np.arccos(NSIGMA_TCPH/NSIGMA_TCSH)):7.2f}° + nπ)')
print(f'Δμx TCS.H2.B1 (deg): {np.rad2deg((tw["mux", "tcs.h2.b1"] - tw["mux", "tcp.h.b1"])*2*np.pi):7.2f} (ideal {180 - np.rad2deg(np.arccos(NSIGMA_TCPH/NSIGMA_TCSH)):7.2f}° + nπ)')
print('\n')
print('############################################################')
print('# Secondary vertical betatron collimators')
print('############################################################')
print(f'Δμy TCS.V1.B1 (deg): {np.rad2deg((tw["muy", "tcs.v1.b1"] - tw["muy", "tcp.v.b1"])*2*np.pi):7.2f} (ideal {np.rad2deg(np.arccos(NSIGMA_TCPV/NSIGMA_TCSV)):7.2f}° + nπ)')
print(f'Δμy TCS.V2.B1 (deg): {np.rad2deg((tw["muy", "tcs.v2.b1"] - tw["muy", "tcp.v.b1"])*2*np.pi):7.2f} (ideal {180 - np.rad2deg(np.arccos(NSIGMA_TCPV/NSIGMA_TCSV)):7.2f}° + nπ)')
print('\n')
print('############################################################')
print('# Secondary off-momentum collimators')
print('############################################################')
print(f'Δμx TCS.HP1.B1 (deg): {np.rad2deg((tw["mux", "tcs.hp1.b1"] - tw["mux", "tcp.hp.b1"])*2*np.pi):7.2f} (ideal {np.rad2deg(np.arccos(NSIGMA_TCPHP/NSIGMA_TCSHP)):7.2f}° + nπ)')
print(f'Δμx TCS.HP2.B1 (deg): {np.rad2deg((tw["mux", "tcs.hp2.b1"] - tw["mux", "tcp.hp.b1"])*2*np.pi):7.2f} (ideal {180 - np.rad2deg(np.arccos(NSIGMA_TCPHP/NSIGMA_TCSHP)):7.2f}° + nπ)')

############################################################
# Install SR collimators
############################################################
for ip_index in [1, 2, 3, 4]:
    for prefix in SR_COLL_PREFIX:
        env.new(prefix + f'.{ip_index}.b1', xt.Marker)
        env.new(prefix + f'.{ip_index}.b1_aper', xt.LimitEllipse, a=R_BEAMPIPE, b=R_BEAMPIPE)

line.insert([
    # Upstream of IPD
    env.place('tcr.h.c2.1.b1', at=-S_MARGIN, from_='qc2l2.1_entry'),
    env.place('tcr.h.c2.1.b1_aper', at=-S_MARGIN, from_='qc2l2.1_entry'),
    env.place('tcr.v.c2.1.b1', at=-S_MARGIN*3, from_='qc2l2.1_entry'),
    env.place('tcr.v.c2.1.b1_aper', at=-S_MARGIN*3, from_='qc2l2.1_entry'),
    env.place('tcr.h2.c0.1.b1', at=35.06, from_='qc0l.1_exit'),
    env.place('tcr.h2.c0.1.b1_aper', at=35.06, from_='qc0l.1_exit'),
    env.place('tcr.h.c0.1.b1', at=S_MARGIN*3 + 0.1, from_='qc0l.1_exit'),
    env.place('tcr.h.c0.1.b1_aper', at=S_MARGIN*3 + 0.1, from_='qc0l.1_exit'),
    env.place('tcr.v.c0.1.b1', at=S_MARGIN + 0.1, from_='qc0l.1_exit'),
    env.place('tcr.v.c0.1.b1_aper', at=S_MARGIN + 0.1, from_='qc0l.1_exit'),
    env.place('tcr.h.wl.1.b1', at=-(S_MARGIN + 0.1), from_='qc3l.1_entry'),
    env.place('tcr.h.wl.1.b1_aper', at=-(S_MARGIN + 0.1), from_='qc3l.1_entry'),
    # Upstream of IPG
    env.place('tcr.h.c2.2.b1', at=-S_MARGIN, from_='qc2l2.2_entry'),
    env.place('tcr.h.c2.2.b1_aper', at=-S_MARGIN, from_='qc2l2.2_entry'),
    env.place('tcr.v.c2.2.b1', at=-S_MARGIN*3, from_='qc2l2.2_entry'),
    env.place('tcr.v.c2.2.b1_aper', at=-S_MARGIN*3, from_='qc2l2.2_entry'),
    env.place('tcr.h2.c0.2.b1', at=35.06, from_='qc0l.2_exit'),
    env.place('tcr.h2.c0.2.b1_aper', at=35.06, from_='qc0l.2_exit'),
    env.place('tcr.h.c0.2.b1', at=S_MARGIN*3 + 0.1, from_='qc0l.2_exit'),
    env.place('tcr.h.c0.2.b1_aper', at=S_MARGIN*3 + 0.1, from_='qc0l.2_exit'),
    env.place('tcr.v.c0.2.b1', at=S_MARGIN + 0.1, from_='qc0l.2_exit'),
    env.place('tcr.v.c0.2.b1_aper', at=S_MARGIN + 0.1, from_='qc0l.2_exit'),
    env.place('tcr.h.wl.2.b1', at=-(S_MARGIN + 0.1), from_='qc3l.2_entry'),
    env.place('tcr.h.wl.2.b1_aper', at=-(S_MARGIN + 0.1), from_='qc3l.2_entry'),
    # Upstream of IPJ
    env.place('tcr.h.c2.3.b1', at=-S_MARGIN, from_='qc2l2.3_entry'),
    env.place('tcr.h.c2.3.b1_aper', at=-S_MARGIN, from_='qc2l2.3_entry'),
    env.place('tcr.v.c2.3.b1', at=-S_MARGIN*3, from_='qc2l2.3_entry'),
    env.place('tcr.v.c2.3.b1_aper', at=-S_MARGIN*3, from_='qc2l2.3_entry'),
    env.place('tcr.h2.c0.3.b1', at=35.06, from_='qc0l.3_exit'),
    env.place('tcr.h2.c0.3.b1_aper', at=35.06, from_='qc0l.3_exit'),
    env.place('tcr.h.c0.3.b1', at=S_MARGIN*3 + 0.1, from_='qc0l.3_exit'),
    env.place('tcr.h.c0.3.b1_aper', at=S_MARGIN*3 + 0.1, from_='qc0l.3_exit'),
    env.place('tcr.v.c0.3.b1', at=S_MARGIN + 0.1, from_='qc0l.3_exit'),
    env.place('tcr.v.c0.3.b1_aper', at=S_MARGIN + 0.1, from_='qc0l.3_exit'),
    env.place('tcr.h.wl.3.b1', at=-(S_MARGIN + 0.1), from_='qc3l.3_entry'),
    env.place('tcr.h.wl.3.b1_aper', at=-(S_MARGIN + 0.1), from_='qc3l.3_entry'),
    # Upstream of IPA
    env.place('tcr.h.c2.4.b1', at=-S_MARGIN, from_='qc2l2.4_entry'),
    env.place('tcr.h.c2.4.b1_aper', at=-S_MARGIN, from_='qc2l2.4_entry'),
    env.place('tcr.v.c2.4.b1', at=-S_MARGIN*3, from_='qc2l2.4_entry'),
    env.place('tcr.v.c2.4.b1_aper', at=-S_MARGIN*3, from_='qc2l2.4_entry'),
    env.place('tcr.h2.c0.4.b1', at=35.06, from_='qc0l.4_exit'),
    env.place('tcr.h2.c0.4.b1_aper', at=35.06, from_='qc0l.4_exit'),
    env.place('tcr.h.c0.4.b1', at=S_MARGIN*3 + 0.1, from_='qc0l.4_exit'),
    env.place('tcr.h.c0.4.b1_aper', at=S_MARGIN*3 + 0.1, from_='qc0l.4_exit'),
    env.place('tcr.v.c0.4.b1', at=S_MARGIN + 0.1, from_='qc0l.4_exit'),
    env.place('tcr.v.c0.4.b1_aper', at=S_MARGIN + 0.1, from_='qc0l.4_exit'),
    env.place('tcr.h.wl.4.b1', at=-(S_MARGIN + 0.1), from_='qc3l.4_entry'),
    env.place('tcr.h.wl.4.b1_aper', at=-(S_MARGIN + 0.1), from_='qc3l.4_entry'),
])

############################################################
# Install TCTs
############################################################
for ip_index in [1, 2, 3, 4]:
    for prefix in ['tct.h', 'tct.v']:
        env.new(prefix + f'.{ip_index}.b1', xt.Marker)
        env.new(prefix + f'.{ip_index}.b1_aper', xt.LimitEllipse, a=R_BEAMPIPE, b=R_BEAMPIPE)

# TCT positions hard-coded for now
# TODO: improve this
ds_from_ip_tcth = 705.2 # m
ds_from_ip_tctv = 456.0 # m

line.insert([
    # Upstream of IPD
    env.place('tct.h.1.b1', at=-ds_from_ip_tcth, from_='ipd.2'),
    env.place('tct.h.1.b1_aper', at=-ds_from_ip_tcth, from_='ipd.2'),
    env.place('tct.v.1.b1', at=-ds_from_ip_tctv, from_='ipd.2'),
    env.place('tct.v.1.b1_aper', at=-ds_from_ip_tctv, from_='ipd.2'),
    # Upstream of IPG
    env.place('tct.h.2.b1', at=-ds_from_ip_tcth, from_='ipg.2'),
    env.place('tct.h.2.b1_aper', at=-ds_from_ip_tcth, from_='ipg.2'),
    env.place('tct.v.2.b1', at=-ds_from_ip_tctv, from_='ipg.2'),
    env.place('tct.v.2.b1_aper', at=-ds_from_ip_tctv, from_='ipg.2'),
    # Upstream of IPJ
    env.place('tct.h.3.b1', at=-ds_from_ip_tcth, from_='ipj.2'),
    env.place('tct.h.3.b1_aper', at=-ds_from_ip_tcth, from_='ipj.2'),
    env.place('tct.v.3.b1', at=-ds_from_ip_tctv, from_='ipj.2'),
    env.place('tct.v.3.b1_aper', at=-ds_from_ip_tctv, from_='ipj.2'),
    # Upstream of IPA
    env.place('tct.h.4.b1', at=-ds_from_ip_tcth, from_='ipa.2'),
    env.place('tct.h.4.b1_aper', at=-ds_from_ip_tcth, from_='ipa.2'),
    env.place('tct.v.4.b1', at=-ds_from_ip_tctv, from_='ipa.2'),
    env.place('tct.v.4.b1_aper', at=-ds_from_ip_tctv, from_='ipa.2'),
])

############################################################
# Check TCTs phase advance
############################################################
BOTTLENECK_H = 'qc0l.1..3_aper_exit'
BOTTLENECK_V = 'qc1l2.1..0_aper_exit'

tw = line.twiss4d()
print('\n')
print('############################################################')
print('# Horizontal TCT')
print('############################################################')
print(f'Δμx TCT.H-TCR.H.WL (deg): {np.rad2deg((tw["mux", "tcr.h.wl.1.b1"] - tw["mux", "tct.h.1.b1"])*2*np.pi):7.2f} (ideal 180° + nπ)')
print(f'Δμx TCT.H-TCR.H.C0 (deg): {np.rad2deg((tw["mux", "tcr.h.c0.1.b1"] - tw["mux", "tct.h.1.b1"])*2*np.pi):7.2f} (ideal 180° + nπ)')
print(f'Δμx TCT.H-TCR.H2.C0 (deg): {np.rad2deg((tw["mux", "tcr.h2.c0.1.b1"] - tw["mux", "tct.h.1.b1"])*2*np.pi):7.2f} (ideal 180° + nπ)')
print(f'Δμx TCT.H-TCR.H.C2 (deg): {np.rad2deg((tw["mux", "tcr.h.c2.1.b1"] - tw["mux", "tct.h.1.b1"])*2*np.pi):7.2f} (ideal 180° + nπ)')
print(f'Δμx TCT.H-bottleneck (deg): {np.rad2deg((tw["mux", BOTTLENECK_H] - tw["mux", "tct.h.1.b1"])*2*np.pi):7.2f} (ideal 180° + nπ)')
print('\n')
print('############################################################')
print('# Vertical TCT')
print('############################################################')
print(f'Δμy TCT.V-TCR.V.C0 (deg): {np.rad2deg((tw["muy", "tcr.v.c0.1.b1"] - tw["muy", "tct.v.1.b1"])*2*np.pi):7.2f} (ideal 180° + nπ)')
print(f'Δμy TCT.V-TCR.V.C2 (deg): {np.rad2deg((tw["muy", "tcr.v.c2.1.b1"] - tw["muy", "tct.v.1.b1"])*2*np.pi):7.2f} (ideal 180° + nπ)')
print(f'Δμy TCT.V-bottleneck (deg): {np.rad2deg((tw["muy", BOTTLENECK_V] - tw["muy", "tct.v.1.b1"])*2*np.pi):7.2f} (ideal 180° + nπ)')

############################################################
# Save
############################################################
env.to_json(lattices_dir + '/003_fccee_z_sliced_apertures_collimators.json')