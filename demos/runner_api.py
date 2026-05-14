#!/usr/bin/env python
"""
Demos runner api
Provide examples for setting up a runner object
"""

import RUNNING_COACH.runner as rnr

### Create a runner based on VMA 
Vma = 14.4
R1 = rnr.Runner(Name="Antoine", Vma=Vma)
print("\nRunner data")
print(R1)

### Create a runner based on VO2Max 
VO2Max = 45
R2 = rnr.Runner(Name="Antoine", VO2Max=VO2Max)
print("\nRunner data")
print(R2)

### Weight info can be added
R1.Weight = 90
print("\nRunner data")
print(R1)

### It is also possible to provide FC data (FCMax or Lactate threshold) 
R1.Lactate_threshold = 180
# The runner must be updated to compute missing data FCmax or LT (here FCmax)
print("\nRunner data before update")
print(R1)
R1.Update()
print("Runner data after update")
print(R1)

### Provide the FC zones of the runner
FC_zones = R1.FC_zones()
print("\nFC zones")
print(FC_zones)

### Initialize a runner from a dictionnary
data_dict = {}
data_dict["Name"] = "Anderson"
data_dict["Vma"] = 17.4
data_dict["Weight"] = 80.3
data_dict["Lactate_threshold"] = 170
R2 = rnr.Runner_from_dict(data_dict=data_dict)
print("\nRunner data from dict")
print(R2)




