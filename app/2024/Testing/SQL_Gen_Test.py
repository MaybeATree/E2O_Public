import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import Parser_24 as p
import SQL_Gen_24 as sq
import sqlite3

prompt_1 = 'Find 25 GP practices in England for adult hypertension outreach.'
prompt_2 = 'Identify 25 practices in Stoke-on-Trent for patients with high pressure.'

database_name = 'C:\Git\E2O\SqliteDB\E2ODB_2024.sqlite3'

conn = sqlite3.connect(database_name)
cursor = conn.cursor()

try:
    result = sq.querybuilder(p.e2oparse(prompt_1))
    cursor.execute(result)
except:
    print("Error raised for prompt 1")
else:
    print("No Errors for prompt 1")

try:
    result = sq.querybuilder(p.e2oparse(prompt_2))
    cursor.execute(result)
except:
    print("Error raised for prompt 2")
else:
    print("No Errors for prompt 2")