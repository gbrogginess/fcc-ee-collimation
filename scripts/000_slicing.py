import os
import xtrack as xt

# Make directory to store lattices
os.makedirs('../lattices', exist_ok=True)
lattices_dir = os.path.abspath('../lattices')

env = xt.load('https://gitlab.cern.ch/acc-models/fcc/acc-models-fcc-ee/-/raw/GHC_25/lattices/z/fccee_z.json')
line = env.lines['fccee_p_ring']

line.to_json(lattices_dir + '/fccee_z.json')

# Slice
line.slice_thick_elements(
    slicing_strategies=[
        xt.Strategy(slicing=xt.Uniform(1, mode='thick')), # Default applied to all elements
        xt.Strategy(slicing=xt.Uniform(5, mode='thick'), element_type=xt.RBend),
        xt.Strategy(slicing=xt.Uniform(5, mode='thick'), element_type=xt.Quadrupole),
        xt.Strategy(slicing=xt.Uniform(5, mode='thick'), element_type=xt.Sextupole),
        xt.Strategy(None, element_type=xt.Cavity),
    ])

line.slice_thick_elements(
    slicing_strategies=[
        xt.Strategy(slicing=xt.Uniform(1, mode='thick')), # Default applied to all elements
        xt.Strategy(slicing=xt.Uniform(10, mode='thick'), name='qc1.*', ),
        xt.Strategy(slicing=xt.Uniform(10, mode='thick'), name='qc2.*', )
    ])

line.to_json(lattices_dir + '/000_fccee_z_sliced.json')
