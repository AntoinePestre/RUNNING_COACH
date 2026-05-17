#!/usr/bin/env python
"""
history module 
This module manage runner database (read, save)
"""

from ruamel import yaml
from RUNNING_COACH.runner import Runner, Runner_from_dict, VMA_from_run
from RUNNING_COACH.time import Time, Pace2Speed  
from datetime import datetime
import os.path 

saved_data = [
    # "Name",
    "VO2Max",
    "Vma",
    "FCMax",
    "Lactate_threshold",
    "Weight",
    "HalfCooperDistance",
]

date_today = datetime.now()


def save_data_from_runner(
        runner:Runner,
        date:str|None=None,
        run_type:str|None=None,
        )-> None:
    """
    Add new entry to database from a runner instance.

    :param runner: Runner instance from which data will be saved
    :param data: Date of the new database entry with format D-M-A Ex: 15-8-2026
    :param run_type: Description of the last database entry
    """
    
    # Generic name of the database
    filename = f"database_{runner.Name}.yaml"

    # Check if database with this name exist and if not create it
    if not os.path.isfile(filename):
        print("\nInitialize database")
        _init_database(filename=filename, name=runner.Name)
    
    # Read available data in database
    database_dict = _yaml2dict(filename=filename)

    # Get current date
    if not date:
        date = f"{date_today.day}-{date_today.month}-{date_today.year}"

    # Get runner data to be saved
    data_save = dict()
    for key in saved_data:
        data_save[key] = runner[key]
    
    # Add comments
    if run_type:
        data_save["Run_type"] = run_type

    # Add runner data to the database
    database_dict["Time"][date] = data_save

    # Update the database
    _dict2yaml(data_dict=database_dict,filename=filename)


def get_runner_from_data(
        data:str, 
        when:str, 
        depth:int=5
        ) -> Runner:
    """
    Return a runner from a database.

    :param data: Name of the runner ("John") or name of the database file ("database_John.yaml")
    :param when: Date of the data too be used to build the runner instance. 
                 If when="last" the last database entry will be used.
                 If when="recent" the latest database entry will be using an exponential average. 
    :param depth: Number of recent database entry that will by accounted in the exponential averaged. 
    :return: Runner instance
    """

    # Extract database filename et Runner name
    if data.endswith(".yaml"):
        filename = data
        name = filename.replace("database_", "").replace(".yaml","")
    else:
        filename = f"database_{data}.yaml"
        name = data

    # Get database
    database_dict = _yaml2dict(filename)

    # Select data
    if when == 'last':
        when = list(database_dict["Time"].keys())[-1]
        # Get runner data
        data_runner = database_dict["Time"][when]

    elif when == 'recent':
        data_runner = {
            'VO2Max':0.0, 
            'Vma':0.0,
            'FCMax':0.0,
            'Lactate_threshold':0.0,
            'Weight':0.0
        }
        average_denom = 0.0
        # Pondération pour la moyenne exponentielle
        # mean_exp(X_t) = ( sum_{n=0->depth-1} alpha*(1-alpha)^n * X_{t-n} ) / ( sum_{n=0->depth-1} alpha*(1-alpha)^n )
        alpha = 2 / (depth + 1)
        for i in range(depth):
            idx = -(i+1)
            when = list(database_dict["Time"].keys())[idx]
            data_runner_tmp = database_dict["Time"][when]
            for key in data_runner_tmp.keys():
                if key in list(data_runner.keys()):
                    try :
                        # data_runner[key] += data_runner_tmp[key] / depth
                        data_runner[key] += data_runner_tmp[key] * alpha*(1-alpha)**i
                    except TypeError :
                        pass
            average_denom += alpha*(1-alpha)**i
        for key in data_runner.keys():
            data_runner[key] *= 1 / average_denom

    else:
        data_runner = database_dict["Time"][when]

    # Generate runner instance
    tmp_runner = Runner_from_dict(data_dict=data_runner, Runner_name=name)
    
    return tmp_runner


def add_data_from_run(
        Name:str, 
        date:str|None=None,
        Save:bool=True, 
        FC_run:int|None=None, 
        Pace_run:Time|None=None, 
        Dplus_run:float|None=None,
        Distance_run:float|None=None,
        type_run:str|None=None, 
        **kwargs
        ) -> Runner:
    """
    Add new database entry from a run (FC and Pace) and/or user inputs

    :param Name: Name of the runner (Name of the database). The last database entry will be used as reference. 
    :param date: Date corresponding to the new database entry
    :param Save: Flag to save new data (if False data are computed but not stored)
    :param FC_run: FC of the run corresponding to the new entry. If given, Pace_run is required
    :param Dplus_run: Total positive elevation gain [m] of the run. If given, Distance_run is required
    :param Distance_run: Total distance of the run [m]. Not used if Dplus_run = None
    :param Pace_run: Pace of the run corresponding to the new entry. If given, FC_run is required
    :param **kwargs: Additional parameter to be saved in the database. Must correspond to a Runner attribute: Vma, VO2Max, FCMax, Lactate_threshold, Weight.
    :return: Resulting runner instance. 

    """
    
    ### Checks
    if FC_run and not Pace_run:
        raise ValueError("Pace_run parameter must be provided with FC_run")
    if Pace_run and not FC_run:
        raise ValueError("FC_run parameter must be provided with Pace_run")
    
    ### Restore data from database
    Current_runner = get_runner_from_data(data=Name,when="last")

    ### Update data
    kwargs_names = list(kwargs.keys())
    for key in kwargs_names:

        if kwargs[key]: # Avoid case where kwargs[key] = None

            if key == "Weight":
                print("\nNew weight:")
                print(f"{kwargs[key]} kg")
                Current_runner.Weight = kwargs[key]

            elif key == "FCMax":
                print("\nNew FC max:")
                print(f"{kwargs[key]} bpm")
                Current_runner.FCMax = kwargs[key]
                Current_runner.Lactate_threshold = None
                Current_runner.Update()

            elif key == "Lactate_threshold":
                print("\nNew Lactate threshold:")
                print(f"{kwargs[key]} bpm")
                Current_runner.Lactate_threshold = kwargs[key]
                Current_runner.Update()

            elif key == "Vma":
                print("\nNew Vma :")
                print(f"{kwargs[key]} m/s")
                Current_runner.Vma = kwargs[key]
                Current_runner.Update()

            elif key == "VO2Max":
                print("\nNew VO2max:")
                print(f"{kwargs[key]} ml/kg/min")
                Current_runner.VO2Max = kwargs[key]
                Current_runner.Vma = None
                Current_runner.Update()
            
            else:
                raise KeyError(f"Keyword {key} not available in Runner object.")

    ### Update data from run results
    if FC_run and Pace_run:
        print("\nNew Vma from run:")
        VMA_run = VMA_from_run(FC_run, Pace2Speed(Pace_run), Current_runner, Dplus_run, Distance_run)
        print(f"{VMA_run} m/s")
        Current_runner.Vma = VMA_run
        Current_runner.Update()
    else:
        if not type_run:
            type_run = "Not run"
    
    print("\nNew runner data:")
    print(Current_runner)   

    ### Save data to the database
    if Save : 
        print("\nSaving new data:")
        save_data_from_runner(runner=Current_runner, date=date, run_type=type_run)

    return Current_runner


def extract_data(
        database:str,
        quantity:str
        ) -> list:
    """
    Extract quantities from a runner database

    :param database: Name of the database
    :param quantity: Quantity of interest to be extracted
    :return: list of quantities found in the database
    """

    if quantity not in saved_data + ["date"]:
        raise KeyError(f"The quantity {quantity} cannot be accessed from database. "
                       f"Only {saved_data} are availables.")
    # Extract database filename et Runner name
    if database.endswith(".yaml"):
        filename = database
    else:
        filename = f"database_{database}.yaml"

    # Get database
    database_dict = _yaml2dict(filename)

    data_date = list(database_dict["Time"].keys())
    if quantity == "date":
        data = data_date
    else:
        data = [database_dict["Time"][date][quantity] for date in data_date]

    return data


def _dict2yaml(
        data_dict:dict, 
        filename:str
        ) -> None:
    """
    Write a datadict in a yaml file

    :param data_dict: Dictionnary of data to be written
    :param filename: Name of the file to be written
    """
    with open(filename, 'w') as outfile:
        yaml_obj = yaml.YAML(pure=True)
        yaml_obj.default_flow_style = False
        yaml_obj.indent(mapping=2, sequence=4, offset=2)
        yaml_obj.width = None
        yaml_obj.sort_base_mapping_type_on_output = None
        yaml_obj.dump(data_dict, outfile)


def _yaml2dict(
        filename:str
        )->dict:
    """
    Return a dictionnary of data from a .yaml file

    :param filename: Name of the file to be read
    :return: Dictionnary of data
    """
    with open(filename, 'r') as infile:
        yaml_obj = yaml.YAML(pure=True)
        yaml_dict = yaml_obj.load(infile)

    return yaml_dict


def _init_database(
        filename:str, 
        name:str
        ) -> None:
    """
    Initialize a new database
    
    :param filename: Name of the database / runner
    :type filename: str
    :param name: Name of the runner
    :type name: str
    """

    data_dict = dict()
    data_dict["Name"] = name
    data_dict["Time"] = dict()

    _dict2yaml(data_dict=data_dict,filename=filename)

