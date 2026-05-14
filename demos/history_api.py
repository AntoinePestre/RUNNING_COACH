#!/usr/bin/env python
"""
Demos history api
Provide examples for managing hystory data
"""

import RUNNING_COACH.runner as rnr
import RUNNING_COACH.history as hst

R1 = rnr.Runner(Name="Antoine", Vma=15, FCMax=200)
print("\nRunner data")
print(R1)

# hst.save_data_from_runner(R1)

# hst.get_runner_from_data(data="database_Antoine.yaml",when="19-2-2026")
# R2 = hst.get_runner_from_data(data="Antoine",when="19-2-2026")
R2 = hst.get_runner_from_data(data="Antoine",when="last")

print("\nRunner data")
print(R2)

