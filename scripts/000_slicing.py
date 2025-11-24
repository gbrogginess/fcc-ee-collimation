import os
import xtrack as xt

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
    "Bend"
    "RBend",
    "Quadrupole",
    "Sextupole",
]

# Make directory to store lattices
os.makedirs('../lattices', exist_ok=True)
lattices_dir = os.path.abspath('../lattices')

env = xt.load('https://gitlab.cern.ch/acc-models/fcc/acc-models-fcc-ee/-/raw/GHC_25/lattices/z/fccee_z.json')
line = env.lines['fccee_p_ring']

# Set appropriate models and integrators
tt = env.fccee_p_ring.get_table()
tt_bend = tt.rows[(tt.element_type=='Bend') | (tt.element_type=='RBend')]
tt_quad = tt.rows[(tt.element_type=='Quadrupole')]
tt_sext = tt.rows[(tt.element_type=='Sextupole')]
tt_doublet = tt_quad.rows['qc1.*|qc2.*']

env.set(tt_bend, integrator='uniform', num_multipole_kicks=3, model='mat-kick-mat')
env.set(tt_quad, integrator='uniform', num_multipole_kicks=5, model='mat-kick-mat')
env.set(tt_sext, integrator='yoshida4', num_multipole_kicks=1, model='drift-kick-drift-expanded')
env.set(tt_doublet, integrator='yoshida4', num_multipole_kicks=200, model='drift-kick-drift-exact')

############################################################
# Aperture assignment
############################################################
tab = line.get_table()

ip_names = ["ipa.1", "ipd.1", "ipg.1", "ipj.1"]

qc1_names = tab.rows[".*qc1.*"].name
qc2_names = tab.rows[".*qc2.*"].name

for nn, ee in zip(tab.name, tab.element_type):
    if ee in NEEDS_APERTURE:
        if nn in ip_names:
            env.new(nn + '_aper', xt.LimitEllipse, a=INNER_BPIPE_RADIUS_IP, b=INNER_BPIPE_RADIUS_IP)
            env[nn].name_associated_aperture = nn + '_aper'
        if nn in qc1_names:
            env.new(nn + '_aper', xt.LimitEllipse, a=INNER_BPIPE_RADIUS_QC1, b=INNER_BPIPE_RADIUS_QC1)
            env[nn].name_associated_aperture = nn + '_aper'
        if nn in qc2_names:
            env.new(nn + '_aper', xt.LimitEllipse, a=INNER_BPIPE_RADIUS_QC2, b=INNER_BPIPE_RADIUS_QC2)
            env[nn].name_associated_aperture = nn + '_aper'

        env.new(nn + 'aper', xt.LimitEllipse, a=BPIPE_RADIUS, b=BPIPE_RADIUS)
        env[nn].name_associated_aperture = nn + 'aper'

############################################################
# Install SR masks
############################################################
for ip_index in [1, 2, 3, 4]:
    env.new(f'tcrm.c1.{ip_index}.b1', xt.LimitRect, min_x=-0.007, max_x=0.007, min_y=-0.013, max_y=0.013)
    env.new(f'tcrm.c2.{ip_index}.b1', xt.LimitEllipse, a=0.015, b=0.015)

line.insert([
    env.place('tcrm.c1.1.b1', at=0.42,  from_='qc1l1.1@end'),
    env.place('tcrm.c2.1.b1', at=-0.03, from_='qc1l3.1@start'),
    env.place('tcrm.c1.2.b1', at=0.42,  from_='qc1l1.2@end'),
    env.place('tcrm.c2.2.b1', at=-0.03, from_='qc1l3.2@start'),
    env.place('tcrm.c1.3.b1', at=0.42,  from_='qc1l1.3@end'),
    env.place('tcrm.c2.3.b1', at=-0.03, from_='qc1l3.3@start'),
    env.place('tcrm.c1.4.b1', at=0.42,  from_='qc1l1.4@end'),
    env.place('tcrm.c2.4.b1', at=-0.03, from_='qc1l3.4@start')
])

############################################################
# (Thick) slicing
############################################################
line.slice_thick_elements(
    slicing_strategies=[
        xt.Strategy(slicing=xt.Uniform(1, mode='thick')), # Default applied to all elements
        xt.Strategy(slicing=xt.Uniform(3, mode='thick'), element_type=xt.RBend),
        xt.Strategy(slicing=xt.Uniform(5, mode='thick'), element_type=xt.Quadrupole),
        # xt.Strategy(None, element_type=xt.Sextupole),
        # xt.Strategy(None, element_type=xt.Cavity),
        xt.Strategy(slicing=xt.Uniform(30, mode='thick'), name='qc1.*', ),
        xt.Strategy(slicing=xt.Uniform(30, mode='thick'), name='qc2.*', ),
        xt.Strategy(slicing=xt.Uniform(1), element_type=xt.Multipole),
    ])

env.to_json(lattices_dir + '/000_fccee_z_sliced_apertures.json')
