#!/usr/bin/env python
"""
Test runner functionalities
"""

import RUNNING_COACH.runner as runner

def test_runner_init():
    # Test initialization
    Runner1 = runner.Runner(Name="John Wick", Vma=15.1)
    assert Runner1.Name == "John Wick"
    assert Runner1.Vma == 15.1
    assert Runner1.VO2Max == 52.85
    assert Runner1.HalfCooperDistance == 1510.0

    # Test aditial info with update
    Runner1.FCMax = 200
    Runner1.Weight = 90
    assert Runner1.FCMax == 200
    assert Runner1.Weight == 90
    assert Runner1.Lactate_threshold == None
    Runner1.Update()
    assert Runner1.Lactate_threshold == 180

def test_runner_init_from_dict():
    data_dict = {}
    data_dict["Name"] = "Anderson"
    data_dict["Vma"] = 17.4
    data_dict["Weight"] = 80.3
    data_dict["Lactate_threshold"] = 170
    Runner1 = runner.Runner_from_dict(data_dict)
    assert Runner1.Name == data_dict["Name"]
    assert Runner1.Vma == data_dict["Vma"]
    assert Runner1.Lactate_threshold == data_dict["Lactate_threshold"]
    assert Runner1.Weight == data_dict["Weight"]
    assert Runner1.VO2Max == data_dict["Vma"]*3.5
    assert Runner1.HalfCooperDistance == data_dict["Vma"]*100
    assert Runner1.FCMax == round(data_dict["Lactate_threshold"] / 0.9)

def test_prediction():
    Runner1 = runner.Runner(Name="John Wick", Vma=15.1)

    # Test generic prediction
    Speed, Pace, Duration = Runner1.prediction(distance=10_000)
    assert Speed == 13.286333600963076 
    assert int(Pace.minutes) == 4 and int(Pace.seconds) == 30
    assert int(Duration.minutes) == 45 and int(Duration.seconds) == 9

    # Test weight effect 
    Runner1 = runner.Runner(Name="John Wick", Vma=15.1, Weight=90)
    Speed, Pace, Duration = Runner1.prediction(distance=10_000, weight=80)
    assert Speed == 14.94712530108346
    assert int(Pace.minutes) == 4 and int(Pace.seconds) == 0
    assert int(Duration.minutes) == 40 and int(Duration.seconds) == 8

    # Test prediction in future
    Speed, Pace, Duration = Runner1.prediction(distance=10_000, nb_days=30)
    assert Speed == 13.537730641662472
    assert int(Pace.minutes) == 4 and int(Pace.seconds) == 25
    assert int(Duration.minutes) == 44 and int(Duration.seconds) == 19

    # Test prediction with gain elevation
    Speed, Pace, Duration = Runner1.prediction(distance=10_000, Dplus=500)
    assert Speed == 8.636116840626 
    assert int(Pace.minutes) == 6 and int(Pace.seconds) == 56
    assert int(Duration.hours) == 1 and int(Duration.minutes) == 9 and int(Duration.seconds) == 28

def test_FC_zones():
    # Test zones de FC
    Runner1 = runner.Runner(Name="John Wick", Vma=15.1, FCMax=200)
    Zones = Runner1.FC_zones()
    assert Zones["Z5"] == (190, 200)
    assert Zones["Z4"] == (170, 190)
    assert Zones["Z3"] == (150, 170)
    assert Zones["Z2"] == (130, 150)
    assert Zones["Z1"] == (110, 130)

def test_FC_from_speed():
    # Test FC computation from speed
    Runner1 = runner.Runner(Name="John Wick", Vma=15.1, FCMax=200)
    FC = runner.FC_from_Speed(runner=Runner1, speed=12.5)
    assert FC == 171.3978882693877

def test_speed_from_FC():
    # Test speed computation from FC
    Runner1 = runner.Runner(Name="John Wick", Vma=15.1, FCMax=200)
    Speed = runner.Speed_from_FC(runner=Runner1, FC=190)
    assert Speed == 15.478944141342957

def test_VMA_from_run():
    # Test VMA computation from a run 
    Runner1 = runner.Runner(Name="John Wick", Vma=15.1, FCMax=200)
    FC = 190
    Speed = runner.Speed_from_FC(runner=Runner1, FC=190)
    VMA = runner.VMA_from_run(FC=FC, speed=Speed, runner=Runner1)
    # The VMA predicted should be consistant to the Runner.Vma because the Speed is computed from the Runner data
    assert VMA == Runner1.Vma
    # Test also a different valeu from the init Runner.VMA
    VMA = runner.VMA_from_run(FC=180, speed=12, runner=Runner1)
    assert VMA == 13.296169986988186