#!/usr/bin/env python
"""
runner module
This module contains the Runner object definition and method associated
"""

from RUNNING_COACH.time import Time, Speed2Pace, Calc_duration, Calc_speed
from dataclasses import dataclass, field, fields
import scipy.interpolate as scipy_interp
import scipy.optimize as scipy_optimize
import numpy as np
from typing import Tuple, Optional, cast, Any, Callable


@dataclass
class Runner:
    """
    State class defines the statistics of a runner
    """

    Name: str 

    VO2Max: Optional[float] = None #[ml/kg/mn]
    Vma: Optional[float] = None #[m/s]

    FCMax: Optional[int] = None #[bpm/min]
    Lactate_threshold: Optional[int] = None #[bpm/min]

    Weight: Optional[float] = None #[kg]

    HalfCooperDistance: float = field(init=False) #[m]
    VMApercent_func_Dist: scipy_interp.UnivariateSpline = field(init=False,repr=False)
    VMApercent_func_FC: scipy_interp.UnivariateSpline = field(init=False,repr=False)

    # Le fait d'utiliser @property ici permet d'utiliser Runner.VMA en étant sur que VMA est un float
    @property
    def VMA(self) -> float:
        if self.Vma is None:
            raise ValueError("Vma non définie")
        return self.Vma


    def __post_init__(self):
        """
        Python built in method initialize data after object creation 
        """
        if self.Vma:
            self.Vma = float(self.Vma)
            self.VO2Max = _VMA_to_VO2(self.Vma)
        if not self.Vma and self.VO2Max:
            self.VO2Max = float(self.VO2Max)
            self.Vma = _VO2_to_VMA(self.VO2Max)
        
        if self.Vma:
            self.HalfCooperDistance = _VMA_to_HalfCooper(cast(float,self.Vma))
            self.VMApercent_func_Dist = _VMA_distance_correl(self.HalfCooperDistance, self.Vma)

        if not self.Lactate_threshold and self.FCMax:
            self.Lactate_threshold = _FCMax_to_LT(self.FCMax)
        if self.Lactate_threshold:
            self.FCMax = _LT_to_FCMax(self.Lactate_threshold)

        if self.FCMax and self.Lactate_threshold:
            self.VMApercent_func_FC = _VMA_FC_correl(self.FCMax, self.Lactate_threshold)


    def __setitem__(self,item:str,value:int|float) -> None:
        """
        Python built in method to modify object 
        
        :param item: item to be modified
        :param value: value to set
        """
        self.__dict__[item] = value

    
    def __getitem__(
            self,
            item:str
            ) -> Any:
        """
        Python built in method to get specific object data
        
        :param item: item to get
        """
        return self.__dict__[item]
    

    def Update(
            self, 
            mute:bool=True
            ) -> None:
        """
        Update the runner object after new attributes modifications
        """


        if not mute:
            print("\nUpdating Runner statistics")
        self.__post_init__()


    def prediction(
            self, 
            distance:float,
            weight:float|None = None,
            Dplus:float|None = None,
            nb_days:int = 0,
            ) -> Tuple[float, Time, Time]:
        """
        Provide prediction of speed, pace and duration for a given distance
        
        :param distance: Distance to run [m]
        :type distance: float
        :param weight: Weight used for the prediction [kg]. If no value are given the runner weight is used
        :type weight: float
        :param Dplus: Total elevation gain of the run 
        :type Dplus: float
        :param nb_days: Prediction in the future in nb_days
        :type nb_days: int
        :return: Speed [km/h], pace [h:min:s/km] and duration [h:min:s]
        :rtype: Tuple[float, Any, Any]
        """

        FACTEUR_DAYS = 1/30

        if not isinstance(self.VO2Max, float|int):
            raise TypeError("self.VO2Max should be of type float or int")
        
        if weight:
            if not isinstance(self.Weight, float|int):
                raise TypeError("self.Weight should be of type float or int")
            VO2Max = self.VO2Max * self.Weight / weight 
        else:
            VO2Max = self.VO2Max
            
        VO2Max = VO2Max + nb_days * FACTEUR_DAYS

        VMA = _VO2_to_VMA(VO2Max)
        Speed = _Speed_prediction(distance, VMA, self.VMApercent_func_Dist)

        Pace = Speed2Pace(Speed)
        Duration = Calc_duration(Speed, distance)

        if Dplus:
            Speed, Pace, Duration = Dplus_correction(Speed, Dplus, distance)

        return Speed, Pace, Duration
    

    def FC_zones(self) -> dict:
        """
        Give FC zones

        :return: FC zones [bpm/min]
        :rtype: dict
        """
        if not isinstance(self.FCMax, int):
            raise TypeError("self.FCMax should be of type int")
        
        FC_zones = {
            "Z5" : (round(self.FCMax * 0.95), round(self.FCMax)),
            "Z4" : (round(self.FCMax * 0.85), round(self.FCMax * 0.95)),
            "Z3" : (round(self.FCMax * 0.75), round(self.FCMax * 0.85)),
            "Z2" : (round(self.FCMax * 0.65), round(self.FCMax * 0.75)),
            "Z1" : (round(self.FCMax * 0.55), round(self.FCMax * 0.65)),
        }
        return FC_zones
    
def Runner_from_dict(
        data_dict:dict,
        Runner_name:str|None=None,
        ) -> Runner:
    """
    Generate a runner object from a dict
    The given dict must contain at least the key "Name"
    
    :param data_dict: Input dict containning runner data
    :type data_dict: dict
    :param Runner_name: Optional parameter to provide Runner name if not available in data_dict
    :type Runner_name: str | None
    :return: Runner object 
    :rtype: Runner
    """
    if not Runner_name:
        try :
            Runner_name = data_dict["Name"]
        except :
            raise KeyError('"Name" not found in data_dict. Runner name can be given with "Runner_name" parameter' )

    if not isinstance(Runner_name, str):
        raise TypeError("Runner_name should be of type str")
    
    generated_runner = Runner(Name=Runner_name)

    for field in fields(generated_runner):
        if field.name in data_dict.keys():
            generated_runner[field.name] = data_dict[field.name]

    generated_runner.Update()

    return generated_runner


def _Speed_prediction(
        distance:float,
        Vma:float,
        VMApercent_func_Dist:scipy_interp.UnivariateSpline,
        ) -> float:
    """
    Predict speed for a given distance, Vma, and based on the VMApercent_func_Dist correlation
    
    :param distance: Distance to run [m]
    :type distance: float
    :param Vma: Vma [km/h]
    :type Vma: float
    :param VMApercent_func_Dist: Correlation for Vma percentage as a function of distance
    :type VMApercent_func_Dist: scipy_interp.UnivariateSpline
    :return: Speed prediction
    :rtype: float
    """
    return float(np.asarray(Vma) * VMApercent_func_Dist(distance) / 100.0)
    

def _VMA_to_HalfCooper(
        Vma:float,
        ) -> float:
    """
    Return distance [m] of Half Copper test [ml/kg/mn] given Vma [km/h]
    
    :param VO2Max: VO2Max 
    :type VO2Max: float
    :return: Vma [km/h]
    :rtype: float
    """
    return Vma * 100


def _VO2_to_VMA(
        VO2Max:float,
        ) -> float:
    """
    Return Vma in [km/h] given VO2Max [ml/kg/mn]
    
    :param VO2Max: VO2Max [ml/kg/mn]
    :type VO2Max: float
    :return: Vma [km/h]
    :rtype: float
    """
    return VO2Max / 3.5


def _VMA_to_VO2(
        Vma:float,
        ) -> float:
    """
    Return VO2 [ml/kg/mn] given Vma [km/h]
    
    :param Vma: Vitesse Maximale Aerobie [km/h]
    :type Vma: float
    :return: VO2MAx [ml/kg/mn]
    :rtype: float
    """
    return Vma * 3.5 


def _VMA_distance_correl(
        HalfCooper:float,
        VMA:float,
        ) -> scipy_interp.UnivariateSpline:
    """
    Get correlation Vma percentage as a function of distance [m]
    
    :param HalfCooper: Half-Cooper distance [m]
    :type HalfCooper: float
    :param VMA: VMA
    :type VMA: float
    :return: Correlation for Vma percentage as a function of distance
    :rtype: UnivariateSpline
    """
    Forme = 0 # Param [0,1] de forme marathon qui doit tenir compte de l'habitude à faire des longues distance
    VMApercent = [  100,        96,    92,    90,   88,     80+(2.5*Forme), 73+(5*Forme), 5*100/VMA+(12*Forme)] # Monter les pourcentage (pour les courtes distances => Faire ne sorte que 90 coresponde à la distance Seuil)
    RefDistances = [HalfCooper, 3_000, 5_000, 8000, 10_000, 21_100,         42_200,       100_000]

    return scipy_interp.UnivariateSpline(RefDistances,VMApercent,s=0.1)


def _VMA_FC_correl(
        FCMax:int,
        LT:int,
        ) -> scipy_interp.UnivariateSpline:
    """
    Get correlation Vma percentage as a function of FC [bpm]
    
    :param FCMax: FCMax [bpm/min]
    :type HalfCooper: float
    :param LT: Lactate threshold [bpm/min]
    :type LT: int
    :return: Correlation for Vma percentage as a function of FC
    :rtype: UnivariateSpline
    """
    # RefFC = [80, FCMax*0.62, FCMax*0.66, FCMax*0.70, FCMax*0.74, FCMax*0.78, FCMax*0.82, FCMax*0.86, LT, FCMax*0.92, FCMax*0.94, FCMax*0.96, FCMax*0.98, FCMax] 
    RefFC =      [80, FCMax*0.69, FCMax*0.72, FCMax*0.75, FCMax*0.78, FCMax*0.81, FCMax*0.84, FCMax*0.87, LT, FCMax*0.92, FCMax*0.94, FCMax*0.96, FCMax*0.98, FCMax] 
    VMApercent = [0,  55,         60,         65,         70,         75,         80,         85,         90, 95,         100,        105,        110,        115]

    return scipy_interp.UnivariateSpline(RefFC, VMApercent, s=0.1)


def _FCMax_to_LT(
        FCMax:int,
        ) -> int:
    """
    Return Lactate threshold [bpm/min] given FCMax [bpm/min]
    
    :param FCMax: FCMax [bpm/min]
    :type FCMax: int
    :return: Lactate threshold [bpm/min]
    :rtype: int
    """
    return round(FCMax * 0.9) 


def _LT_to_FCMax(
        LT:int,
        ) -> int:
    """
    Return FCMax [bpm/min] given Lactate threshold [bpm/min]
    
    :param LT: Lactate threshold [bpm/min]
    :type LT: int
    :return: FCMax [bpm/min]
    :rtype: int
    """
    return round(LT /0.9) 


def FC_from_Speed(
        runner:Runner, 
        speed:float,
        ) -> float:
    """
    Return expected FC corresponding to speed for a given runner.
    
    :param runner: Runner object
    :type runner: Runner
    :param speed: Speed at which we want to get FC
    :type speed: float
    :return: Expected FC corresponding to the speed
    :rtype: int
    """
    if not isinstance(runner.Vma, float|int):
        raise TypeError("runner.Vma should be of type float or int")
    
    f:Callable[[int],float] = lambda x: speed - cast(float,runner.VMApercent_func_FC(x)) * cast(float,runner.Vma) / 100
    FC_expected = scipy_optimize.root_scalar(f,method='newton', x0=runner.Lactate_threshold)
    
    return FC_expected.root


def Speed_from_FC(
        runner:Runner,
        FC:int,
        ) -> float:
    """
    Return Speed corresponding to FC for a given runner
    
    :param runner: Runner object
    :type runner: Runner
    :param FC: FC to evaluate
    :type FC: int
    :return: Speed 
    :rtype: float
    """
    if not isinstance(runner.Vma,float):
        raise Exception("runner.Vma should be a float")
    
    return runner.Vma * cast(float,runner.VMApercent_func_FC(FC)) / 100


def Dplus_correction(
        Speed:float, 
        Dplus:float,
        Distance:float,
        Speed_without_dplus:bool=True,
        ) -> tuple[float,Time,Time]:
    """
    Return Correction of speed, pace and duration accounting for a positive elevation gain. 
    If Speed_without_dplus=True, speed parameter is considered without elevation and and output account for the elevation gain
    If Speed_without_dplus=False, speed parameter is considered already accounting for Dplus, and output provide correction if there was no elevation gain

    :param speed: Speed [m/s]
    :type speed: float
    :param Dplus: Positive elevation gain [m] of the run 
    :type Dplus: float
    :param Distance: Distance [m] of the run 
    :type Distance: float
    :param Speed_without_dplus: Flag indicating if speed parameter already account or not the elevation gain. 
    :type Speed_without_dplus: bool
    :return: Corrected speed [m/s], pace [min/km], and duration [h:min:s]
    :rtype: float, Time, Time
    """
    
    FACTEUR_DPLUS = 7.0 

    if Speed_without_dplus:
        Speed_corrected = Speed * (1 - Dplus * FACTEUR_DPLUS / Distance)
    else:
        Speed_corrected = Speed / (1 - Dplus * FACTEUR_DPLUS / Distance)
    Pace_corrected = Speed2Pace(Speed_corrected)
    Duration = Calc_duration(Speed_corrected, Distance)
    
    return Speed_corrected, Pace_corrected, Duration


# TODO : Devrait être déplacer dans la partie coach.py car c'est un utils qui donne la perf à partir d'un run
def VMA_from_run(
        FC:float,
        speed:float,
        runner:Runner,
        Dplus:float|None=None,
        Distance:float|None=None,
        ) -> float:
    """
    Return Vma corresponding to a the result of a run (FC + speed) for a given runner 

    :param FC: FC [bpm] reached during the run
    :type FC: float
    :param speed: Speed [m/s] reached during the run 
    :type speed: float
    :param runner: Corresponding runner 
    :type runner: Runner
    :param Dplus: Positive elevation gain [m] of the run 
    :type Dplus: float
    :param Distance: Distance [m] of the run 
    :type Distance: float
    :return: Expected VMA [m/s]
    :rtype: int
    """
    # f(VMA) = FC_expected - FC required to find VMA corresponding to the current run results (speed and FC)
    def _f(VMA,FC,speed,Dplus,Distance,runner):
        dummy_runner = Runner(Name="dummy",Vma=VMA, Lactate_threshold=runner.Lactate_threshold)
        speed,_,_ = Dplus_correction(speed, Dplus, Distance, Speed_without_dplus=False)
        FC_expected = FC_from_Speed(dummy_runner,speed)
        return (FC - FC_expected)


    if isinstance(Dplus,float):
        if not Distance:
            raise ValueError("Distance [m] parameter must be provided if Dplus [m] is given")  
    elif not Dplus:
        Dplus = 0.0
        Distance = 1.0
    
    f:Callable[[float],float] = lambda x: _f(x, FC, speed, Dplus, Distance, runner) 
    
    # Uses a Newton algorithm to converge the Vma value that satisfy the given FC and speed.
    VMA_expected = scipy_optimize.root_scalar(f,method='newton', x0=runner.Vma)

    return VMA_expected.root

