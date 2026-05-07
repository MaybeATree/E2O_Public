import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import Parser_24 as p

prompt_1 = 'Find 25 GP practices in England for adult hypertension outreach.'
prompt_2 = 'Identify 25 practices in Stoke-on-Trent for patients with high pressure.'


result = p.e2oparse(prompt_1)

with open("2024/Testing/Results/TA1.1.txt","w") as file:
    file.write(str(result))

result = p.e2oparse(prompt_2)

with open("2024/Testing/Results/TA1.2.txt","w") as file:
    file.write(str(result))
