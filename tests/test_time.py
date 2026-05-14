#!/usr/bin/env python
"""
Test time functionalities
"""

import RUNNING_COACH.time as time

def test_Time_instance():
    # Test generic output
    time_test1 = time.Time(hours=1,minutes=2,seconds=3)
    time_test2 = time.Time(minutes=2,seconds=3)
    time_test3 = time.Time(seconds=3)
    assert str(time_test1) == "1 hours 2 minutes 3 seconds"
    assert str(time_test2) == "2 minutes 3 seconds"
    assert str(time_test3) == "3 seconds"

    # Test conversion
    time_test4 = time.Time(seconds=3662)
    time_test5 = time.Time(hours=1.5)
    time_test6 = time.Time(minutes=10.5)
    assert str(time_test4) == "1 hours 1 minutes 2 seconds"
    assert str(time_test5) == "1 hours 30 minutes 0 seconds"
    assert str(time_test6) == "10 minutes 30 seconds"

def test_Time_second():
    # Test Time.second()
    time_test = time.Time(1,5,10)
    assert time_test.second() == 3910

def test_Speed2Pace():
    # Test Speed2Pace function
    speed = 10.0
    pace = time.Speed2Pace(speed)
    assert pace.minutes == 6.0
    assert pace.hours == 0.0
    assert pace.seconds == 0.0

def test_Pace2Speed():
    # Test Speed2Pace function
    pace = time.Time(minutes=5)
    speed = time.Pace2Speed(pace)
    assert speed == 12.0

def test_Calc_duration():
    # Test Calc_duration function
    speed = 8.0
    distance = 10_000
    duration = time.Calc_duration(speed,distance)
    assert duration.hours == 1
    assert duration.minutes == 15
    assert duration.seconds == 0





