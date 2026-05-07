import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import Parser as p
import SQL_Gen as sq
import sqlite3

prompt_1 = 'Find 25 GP practices in England for adult obesity outreach.'
prompt_2 = 'Identify 25 practices in Stoke-on-Trent with high type-2 diabetes need.'
prompt_3 = 'Top 10 practices in the Birmingham for obesity in adults aged 40 to 70.'
prompt_4 = 'Find 25 practices in Stoke-on-Trent and Birmingham for diabetes in women, focusing on deprived areas.'
prompt_5 = 'Top 25 practices for diabetes in elderly white patients.'
prompt_6 = 'Show me the top 50 practices in the Midlands for adult obesity, prioritising deprived areas.'

database_name = 'C:\Git\E2O\SqliteDB\E2ODB.sqlite3'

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

try:
    result = sq.querybuilder(p.e2oparse(prompt_3))
    cursor.execute(result)
except:
    print("Error raised for prompt 3")
else:
    print("No Errors for prompt 3")

try:
    result = sq.querybuilder(p.e2oparse(prompt_4))
    cursor.execute(result)
except:
    print("Error raised for prompt 4")
else:
    print("No Errors for prompt 4")

try:
    result = sq.querybuilder(p.e2oparse(prompt_5))
    cursor.execute(result)
except:
    print("Error raised for prompt 5")
else:
    print("No Errors for prompt 5")

try:
    result = sq.querybuilder(p.e2oparse(prompt_6))
    cursor.execute(result)
except:
    print("Error raised for prompt 6")
else:
    print("No Errors for prompt 6")