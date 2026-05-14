"""
Test history functionalities
"""

import RUNNING_COACH.history as hst
import RUNNING_COACH.runner as runner
import RUNNING_COACH.time as time
import pytest
import os
from datetime import datetime


def test_save_data_from_runner(clean_save_data_from_runner):
    tmp_runner = runner.Runner(Name="John Wick", Vma=15.1)

    # Fist test with creation of database from scratch
    hst.save_data_from_runner(tmp_runner)
    dict_tmp = hst._yaml2dict("database_John Wick.yaml")

    date_today = datetime.now()
    date1 = f"{date_today.day}-{date_today.month}-{date_today.year}"
    dict_ref = {
       "Name": "John Wick",
       "Time": {
          date1: {
             "VO2Max":52.85,
             "Vma":15.1,
             "FCMax": None,
             "Lactate_threshold": None,
             "Weight": None,
             "HalfCooperDistance":1510.0
          }
       }
    }

    assert dict_tmp == dict_ref

    # Fist test with reuse of existing database + custom date et run_type
    date2 = "1-1-2026"
    run_type = "RUN test"
    hst.save_data_from_runner(tmp_runner,date=date2,run_type=run_type)
    dict_tmp = hst._yaml2dict("database_John Wick.yaml")
    dict_ref = {
       "Name": "John Wick",
       "Time": {
          date1: {
             "VO2Max":52.85,
             "Vma":15.1,
             "FCMax": None,
             "Lactate_threshold": None,
             "Weight": None,
             "HalfCooperDistance":1510.0
          },
          date2: {
             "VO2Max":52.85,
             "Vma":15.1,
             "FCMax": None,
             "Lactate_threshold": None,
             "Weight": None,
             "HalfCooperDistance":1510.0,
             "Run_type": "RUN test"
          },
       }
    }

    assert dict_tmp == dict_ref


def test_get_runner_from_data(create_dummy_database):
    # Test restoring last data
    runner_test = hst.get_runner_from_data(data="database_John.yaml",when="last")
    assert runner_test.VMA == 13.0

    # Test restoring specific data
    runner_test = hst.get_runner_from_data(data="database_John.yaml",when="1-1-2026")
    assert runner_test.VMA == 15.0

    # Test restoring recent data
    runner_test = hst.get_runner_from_data(data="John",when="recent", depth=3)
    assert runner_test.VMA == 13.571428571428571


def test_add_data_from_run(create_dummy_database):
    # Test building a runner from database and new data
    runner_test = hst.add_data_from_run(Name="John",date=None,Save=False,
                                        Weight=80,FCMax=200,Vma=16.0)
    assert runner_test.Name == "John"
    assert runner_test.Weight == 80
    assert runner_test.FCMax == 200
    assert runner_test.VMA == 16.0
    assert runner_test.Lactate_threshold == 180
    assert runner_test.VO2Max == 56.0

    # Test that database is not updated
    runner_database = hst.get_runner_from_data(data="database_John.yaml",when="last")
    assert runner_database.VMA == 13.0

    # Test addading new data and saving to database
    runner_test = hst.add_data_from_run(Name="database_John.yaml",date="4-1-2026",Save=True,
                                        Lactate_threshold=180,
                                        FC_run=190,Pace_run=time.Time(minutes=4, seconds=30),type_run="Seuil")
    assert runner_test.FCMax == 200
    runner_database = hst.get_runner_from_data(data="database_John.yaml",when="last")
    assert runner_database.Lactate_threshold == 180
    assert runner_database.VMA == 13.006916459862978

    # Test type_run in database
    dict_tmp = hst._yaml2dict("database_John.yaml")
    assert dict_tmp["Time"]["4-1-2026"]["Run_type"] == "Seuil"

    # Test adding VO2Max data
    runner_test = hst.add_data_from_run(Name="John",date=None,Save=False,
                                        VO2Max=56)
    assert runner_test.VO2Max == 56


def test_extract_data(create_dummy_database):
    VMA_list = hst.extract_data("John","Vma")
    assert VMA_list == [15, 14, 13]
    VO2_list = hst.extract_data("database_John.yaml","VO2Max")
    assert VO2_list == [52.5, 49, 45.5]


@pytest.fixture
def clean_save_data_from_runner():
    yield
    remove_file(filename="database_John Wick.yaml")


@pytest.fixture
def create_dummy_database():
    tmp_runner = runner.Runner(Name="John", Vma=15)
    hst.save_data_from_runner(tmp_runner,date="1-1-2026")
    tmp_runner = runner.Runner(Name="John", Vma=14)
    hst.save_data_from_runner(tmp_runner,date="2-1-2026")
    tmp_runner = runner.Runner(Name="John", Vma=13)
    hst.save_data_from_runner(tmp_runner,date="3-1-2026")

    yield

    remove_file(filename="database_John.yaml")


def remove_file(filename:str):
    if os.path.exists(filename):
        os.remove(filename)






