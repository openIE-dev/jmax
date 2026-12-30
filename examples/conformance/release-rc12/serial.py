"""Repeat exercise.py with a single Rayon worker in direct manual examples.
The broker already pins isolated jobs to one. Keep all deadlines unchanged.
"""
import runpy, subprocess, os
from pathlib import Path
original=subprocess.run
def serial(*args,**kw):
    if "env" in kw and kw["env"] is not None:
        kw["env"]={**kw["env"],"RAYON_NUM_THREADS":"1"}
    return original(*args,**kw)
os.environ["RAYON_NUM_THREADS"]="1"
subprocess.run=serial
runpy.run_path(str(Path(__file__).with_name("exercise.py")),run_name="__main__")
