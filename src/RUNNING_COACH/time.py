#!/usr/bin/env python
"""
time module 
This module contains the Time object definition and function / methods related to time, pace, duration, speed.
"""

class Time :
    """
    Generic class for time objects
    """

    hours: float
    minutes:float
    seconds:float

    def __init__(self,hours=0.0,minutes=0.0,seconds=0.0):
        self.hours = hours
        self.minutes = minutes
        self.seconds = seconds

        self._convert()

        
    def __str__(self):
        if int(self.hours) > 0:
            return f"{int(self.hours)} hours {int(self.minutes)} minutes {int(self.seconds)} seconds"
        
        if int(self.minutes) > 0:
            return f"{int(self.minutes)} minutes {int(self.seconds)} seconds"
        
        return f"{int(self.seconds)} seconds"
    

    def _convert(self):
        """
        Convertion to provide clear and unique hours:minutes:seconds data
        """

        # Round hours
        self.minutes += (self.hours % 1) * 60
        self.hours -= self.hours % 1

        # Round minutes
        self.seconds += (self.minutes % 1) * 60
        self.minutes -= self.minutes % 1

        # Increases minutes and hours if values exceed 60
        tmp_second = self.seconds % 60
        tmp_minutes = self.minutes + self.seconds // 60

        self.hours += tmp_minutes // 60
        self.minutes = tmp_minutes % 60
        self.seconds = tmp_second


    def second(self):
        """
        Return time data in second
        """

        return self.seconds + self.minutes*60 + self.hours*3600


def Speed2Pace(
        Speed:float,
        ) -> Time:
    """
    Convert speed [km/h] to pace [min/km]
    
    :param Speed: Speed [km/h]
    :type Speed: float
    :return: Pace [min/km]
    :rtype: Time
    """
    return Time(seconds=3600/Speed)


def Pace2Speed(
        Pace:Time,
        ) -> float:
    """
    Convert Pace [Time/km] to speed [km/h]
    
    :param Pace: Pace [Time/km] 
    :type Pace: Time
    :return: Pace [km/h]
    :rtype: float
    """
    return 3600 / Pace.second()


def Calc_duration(
        Speed:float,
        distance:float,
        ) -> Time :
    """
    Compute duration required to run a distance at a given speed
    
    :param Speed: Speed [km/h]
    :type Speed: float
    :param distance: Distance [m]
    :type distance: float
    :return: duration [h:min:s]
    :rtype: Time
    """
    return Time(hours=distance/(Speed*1000))


def Calc_speed(
        duration:Time,
        distance:float,
        ) -> float :
    """
    Compute speed from a duration and a distance. 
    
    :param duration: Duration [h:min:s]
    :type duration: Time
    :param distance: Distance [m]
    :type distance: float
    :return: Speed [km/h]
    :rtype: float
    """    
    return distance/duration.second()/1000*3600
    

