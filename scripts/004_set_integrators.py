import os
import xtrack as xt

############################################################
# Load lattice with apertures and collimators
############################################################
lattices_dir = os.path.abspath("../lattices")
env = xt.load(os.path.join(lattices_dir, "003_fccee_z_sliced_apertures_collimators.json"))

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