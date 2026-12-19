import pandas as pd
import json
import csv 

file_dict = {}
with open("observations.csv", "r", encoding= "utf-8") as file1:
    reader = list(csv.DictReader(file1))

with open("observations.json", "w", encoding= "utf-8") as file2:
    json.dump(reader, file2, indent=2)



