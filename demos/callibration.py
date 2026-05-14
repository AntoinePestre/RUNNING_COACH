#!/usr/bin/env python
"""
Demos runner predictions
Provide examples computing prediction based on runner data
"""

import RUNNING_COACH.runner as rnr
import RUNNING_COACH.time as time
import matplotlib.pyplot as plt
import numpy as np

R1 = rnr.Runner(Name="Antoine", Vma=13.81, Weight=90, Lactate_threshold=186)
print("\nRunner data")
print(R1)

distance = np.arange(100, 100_000, 100)
Speed = R1.VMApercent_func_Dist(distance) * R1.Vma / 100

plt.figure()
plt.plot(distance,Speed)
plt.show()



### Provide the expected FC at a given pace
Pace = time.Time(minutes=5, seconds=0)
print(f"\nExpected FC at Pace {Pace}: ")
FC = rnr.FC_from_Speed(R1,time.Pace2Speed(Pace))
print(f"{FC} bpm")

### Provide the expected pace at a given FC
FC_test = 186
print(f"\nExpected Pace at FC {FC_test}: ")
Speed = rnr.Speed_from_FC(R1,FC_test)
Pace = time.Speed2Pace(Speed)
print(f"Pace = {Pace}")

### Provide the Vma computed from a specific run (FC + speed)
FC_run = 183
Pace_run = time.Time(minutes=4, seconds=58)
print(f"\nCurrent VMA from run : Pace={Pace_run}, FC={FC_run} bpm")
VMA_from_run = rnr.VMA_from_run(FC_run, time.Pace2Speed(Pace_run), R1)
print(f"Vma: {VMA_from_run} m/s")

# R1.Vma = VMA_from_run
# R1.Update()
# print(R1)

Distance_run = 3000  #[m]
Speed, pace, duration = R1.prediction(Distance_run)
print(f"\nCurrent prediction for {Distance_run} m:")
print(f"Speed: {Speed}")
print(f"Pace: {pace}")
print(f"Duration: {duration}")

Distance_run = 5000  #[m]
Speed, pace, duration = R1.prediction(Distance_run)
print(f"\nCurrent prediction for {Distance_run} m:")
print(f"Speed: {Speed}")
print(f"Pace: {pace}")
print(f"Duration: {duration}")

Distance_run = 8000  #[m]
Speed, pace, duration = R1.prediction(Distance_run)
print(f"\nCurrent prediction for {Distance_run} m:")
print(f"Speed: {Speed}")
print(f"Pace: {pace}")
print(f"Duration: {duration}")

Distance_run = 10000  #[m]
Speed, pace, duration = R1.prediction(Distance_run)
print(f"\nCurrent prediction for {Distance_run} m:")
print(f"Speed: {Speed}")
print(f"Pace: {pace}")
print(f"Duration: {duration}")

Distance_run = 21100  #[m]
Speed, pace, duration = R1.prediction(Distance_run)
print(f"\nCurrent prediction for {Distance_run} m:")
print(f"Speed: {Speed}")
print(f"Pace: {pace}")
print(f"Duration: {duration}")

Distance_run = 42200  #[m]
Speed, pace, duration = R1.prediction(Distance_run)
print(f"\nCurrent prediction for {Distance_run} m:")
print(f"Speed: {Speed}")
print(f"Pace: {pace}")
print(f"Duration: {duration}")