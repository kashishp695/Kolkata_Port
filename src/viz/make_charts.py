'''
Author: Prabhnoor
Description: Reads baseline from simulation,
recalculates with +10 % and +15 % crane/berth utilisation,
then computes:

- extra TEU
- ₹10 000/TEU revenue
- idle-engine fuel cut (150 kW → active 200 kW)

Inputs:


Outputs
reports/figures/bar_teu.png: baseline vs optimised
reports/figures/timeline_idle_active.html: interactive time-series per berth
reports/figures/roi_curve.png: % improvement vs. revenue
'''