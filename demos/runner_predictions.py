#!/usr/bin/env python
"""
Demos runner predictions
Provide examples computing prediction based on runner data
"""

import RUNNING_COACH.runner as rnr
import RUNNING_COACH.time as time

# Create a runner based on Vma, Weight, Lactate threshold
R1 = rnr.Runner(Name="Marie", Vma=13.1, Weight=65, FCMax=198)
print("\nRunner data")
print(R1)

### Provide a prediction (speed, pace, duration) for a specific distance
Distance_run = 21100  #[m]
Speed, pace, duration = R1.prediction(Distance_run)
print(f"\nCurrent prediction for {Distance_run} m:")
print(f"Speed: {Speed}")
print(f"Pace: {pace}")
print(f"Duration: {duration}")

### Provide a prediction (speed, pace, duration) for a specific distance at a different weight
weight_target = 65
Speed, pace, duration = R1.prediction(Distance_run, weight=weight_target)
print(f"\nPrediction for {Distance_run} m with weight = {weight_target} kg:")
print(f"Speed: {Speed}")
print(f"Pace: {pace}")
print(f"Duration: {duration}")

### Provide a prediction (speed, pace, duration) for a specific distance in the future
nb_days_target = 90
Speed, pace, duration = R1.prediction(Distance_run, nb_days=nb_days_target)
print(f"\nPrediction for {Distance_run} m in {nb_days_target} days:")
print(f"Speed: {Speed}")
print(f"Pace: {pace}")
print(f"Duration: {duration}")

### Provide the expected FC at a given pace
Pace = time.Time(minutes=6, seconds=27)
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
FC_run = 156
Pace_run = time.Time(minutes=6, seconds=27)
print(f"\nCurrent VMA from run : Pace={Pace_run}, FC={FC_run} bpm")
VMA_from_run = rnr.VMA_from_run(FC_run, time.Pace2Speed(Pace_run), R1)
print(f"Vma: {VMA_from_run} m/s")

