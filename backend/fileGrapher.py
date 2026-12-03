import pandas as pd
import os
def read_CSV(file):
    f = pd.read_csv(file)
    return f
def read_Excel(file):
    f = pd.read_excel(file)
    return f
def read_XVG(file):
    f = pd.read_csv(file, sep=r"\s+", comment="@", header=None, skip_blank_lines=True)
    return f
def generate_points(file):
    filename = file.filename
    filetype = os.path.splitext(filename)[1].lower()
