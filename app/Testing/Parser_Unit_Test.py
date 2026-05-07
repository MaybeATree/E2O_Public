import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import Parser as p

prompt_1 = 'Find 25 GP practices in England for adult obesity outreach.'
prompt_2 = 'Identify 25 practices in Stoke-on-Trent with high type-2 diabetes need.'
prompt_3 = 'Top 10 practices in the Birmingham for obesity in adults aged 40 to 70.'
prompt_4 = 'Find 25 practices in Stoke-on-Trent and Birmingham for diabetes in women, focusing on deprived areas.'
prompt_5 = 'Top 25 practices for diabetes in elderly white patients.'
prompt_6 = 'Show me the top 50 practices in the Midlands for adult obesity, prioritising deprived areas.'


result = p.e2oparse(prompt_1)

with open("Testing/Results/T1.1.txt","w") as file:
    file.write(str(result))

result = p.e2oparse(prompt_2)

with open("Testing/Results/T1.2.txt","w") as file:
    file.write(str(result))

result = p.e2oparse(prompt_3)

with open("Testing/Results/T1.3.txt","w") as file:
    file.write(str(result))

result = p.e2oparse(prompt_4)

with open("Testing/Results/T1.4.txt","w") as file:
    file.write(str(result))

result = p.e2oparse(prompt_5)

with open("Testing/Results/T1.5.txt","w") as file:
    file.write(str(result))

result = p.e2oparse(prompt_6)

with open("Testing/Results/T1.6.txt","w") as file:
    file.write(str(result))