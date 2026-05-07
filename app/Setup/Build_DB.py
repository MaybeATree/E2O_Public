'''
Build_DB.py

Descritpion
--------------------
This script uses the CSVs in the data_processed folder to build a sqlite database
'''

import sqlite3
import pandas as pd

# -------------------------------
# Define paths and variables here
# -------------------------------
input_folder = r'C:\Git\E2O\data_processed' #Set path with processed data
database_name = r'C:\Git\E2O\SqliteDB\E2ODB.sqlite3' #set database name

# --------------------------
# Load CSVs into temp tables
# --------------------------



conn = sqlite3.connect(database_name)
cursor = conn.cursor()



#GP Details
gp_info_csv = pd.read_csv(f'{input_folder}\GP_Info.csv')

gp_info_csv.to_sql('GP_Info_Temp', conn, if_exists='replace', index=False)

#Mapping: GP - ICB - PCN

mapping_csv = pd.read_csv(f'{input_folder}\Mapping.csv',usecols=['PRACTICE_CODE','PCN_CODE','PCN_NAME','ICB_CODE','ICB_NAME'])

mapping_csv.to_sql('Mapping_Temp', conn, if_exists='replace', index=False)

#Postcode Mapping: Postcode - LA - LSOA

postcode_mapping_csv = pd.read_csv(f'{input_folder}\Postcode_Mapping.csv',usecols=['pcds','lsoa21cd','ladcd','lsoa21nm','ladnm'])

postcode_mapping_csv = postcode_mapping_csv.rename(
    columns={
        'pcds': 'Postcode',
        'lsoa21cd': 'LSOA_Code',
        'ladcd': 'LA_Code',
        'lsoa21nm': 'LSOA_Name',
        'ladnm': 'LA_Name'
    }
)

postcode_mapping_csv.to_sql('Postcode_Mapping_Temp', conn, if_exists='replace', index=False)


#DECLARE CONDITIONS BELOW
#-------------------------------------------------------------------------------------------------------------------------------
#Obesity

obesity_csv = pd.read_csv(f'{input_folder}\Obesity_GP.csv',usecols=['Practice code','Register','Prevalence (%)'])

obesity_csv = obesity_csv.rename(
    columns={
        'Practice code': 'Practice_Code',
        'Register': 'Obesity_Count',
        'Prevalence (%)': 'Obesity_Percent'
    }
)

obesity_csv.to_sql('Obesity', conn, if_exists='replace', index=False)

#Diabetes

diabetes_csv = pd.read_csv(f'{input_folder}\Diabetes_GP.csv',usecols=['Practice code','Register','Prevalence (%)'])

diabetes_csv = diabetes_csv.rename(
    columns={
        'Practice code': 'Practice_Code',
        'Register': 'Diabetes_Count',
        'Prevalence (%)': 'Diabetes_Percent'
    }
)

diabetes_csv.to_sql('Diabetes', conn, if_exists='replace', index=False)

#-------------------------------------------------------------------------------------------------------------------------------

#Patient Count by Age

patient_male_csv = pd.read_csv(f'{input_folder}\Patients_Age_Male_GP.csv',usecols=['ORG_CODE','SEX','AGE','NUMBER_OF_PATIENTS'])

patient_male_csv = patient_male_csv.rename(
    columns={
        'ORG_CODE': 'Practice_Code',
        'SEX': 'Gender',
        'AGE': 'Age',
        'NUMBER_OF_PATIENTS': 'Patient_Count'
    }
)

patient_male_csv.to_sql('Patient_Count_Male_Temp', conn, if_exists='replace', index=False)

patient_female_csv = pd.read_csv(f'{input_folder}\Patients_Age_Female_GP.csv',usecols=['ORG_CODE','SEX','AGE','NUMBER_OF_PATIENTS'])

patient_female_csv = patient_female_csv.rename(
    columns={
        'ORG_CODE': 'Practice_Code',
        'SEX': 'Gender',
        'AGE': 'Age',
        'NUMBER_OF_PATIENTS': 'Patient_Count'
    }
)

patient_female_csv.to_sql('Patient_Count_Female_Temp', conn, if_exists='replace', index=False)

#Ethnicity

ethnicity_csv = pd.read_csv(f'{input_folder}\Census_Ethnicity_LA.csv')

ethnicity_csv_unpivot_count = ethnicity_csv.melt(
        id_vars="Area code",
        value_vars=[col for col in ethnicity_csv.columns if "(number)" in col],
        var_name="Ethnicity",
        value_name="Count"
)

ethnicity_csv_unpivot_percent = ethnicity_csv.melt(
        id_vars="Area code",
        value_vars=[col for col in ethnicity_csv.columns if "(percent)" in col],
        var_name="Ethnicity",
        value_name="Percent"
)

ethnicity_csv_unpivot_count["Ethnicity"] = ethnicity_csv_unpivot_count["Ethnicity"].str.replace("\n(number)","")
ethnicity_csv_unpivot_percent["Ethnicity"] = ethnicity_csv_unpivot_percent["Ethnicity"].str.replace("\n(percent)","")

ethnicity_csv_unpivot = ethnicity_csv_unpivot_count.merge(
    ethnicity_csv_unpivot_percent,
    on=["Area code", "Ethnicity"]
)

ethnicity_csv_unpivot = ethnicity_csv_unpivot.rename(
    columns={
        'Area code' : 'LA_Code',
    }
)

ethnicity_csv_unpivot.to_sql('Ethnicity_Temp', conn, if_exists='replace', index=False)

ethnic_group_csv = pd.read_csv(f'{input_folder}\Ethnic_Grouping.csv')

ethnic_group_csv.to_sql('Ethnic_Grouping_Temp', conn, if_exists='replace', index=False)

#Deprivation
deprivation_csv = pd.read_csv(f'{input_folder}\IMD_LSOA.csv',usecols=['LSOA code (2021)','Index of Multiple Deprivation (IMD) Decile (where 1 is most deprived 10% of LSOA'])

deprivation_csv = deprivation_csv.rename(
    columns={
        'LSOA code (2021)': 'LSOA_Code',
        'Index of Multiple Deprivation (IMD) Decile (where 1 is most deprived 10% of LSOA': 'IMD_Score',
    }
)

deprivation_csv.to_sql('Deprivation', conn, if_exists='replace', index=False)

#Creation of GP_Info master table

drop_gp_info_table = '''DROP TABLE IF EXISTS GP_Info'''

cursor.execute(drop_gp_info_table)

create_gp_info_table = ''' CREATE TABLE IF NOT EXISTS GP_Info(
                        Practice_Code VARCHAR(6) NOT NULL,
                        Practice_Name VARCHAR(255) NOT NULL,
                        Address_1 VARCHAR(255),
                        Address_2 VARCHAR(255),
                        Address_3 VARCHAR(255),
                        Town VARCHAR(255),
                        County VARCHAR(255),
                        Postcode VARCHAR(255),
                        Telephone_Number VARCHAR(255),
                        LSOA_Code VARCHAR(10),
                        LA_Code VARCHAR(10),
                        LSOA_Name VARCHAR(255),
                        LA_Name VARCHAR(255),
                        PCN_Code VARCHAR(10),
                        PCN_Name VARCHAR(255),
                        ICB_Code VARCHAR(10),
                        ICB_Name VARCHAR(255)
                        )
                        '''

cursor.execute(create_gp_info_table)

populate_gp_info_table = '''
                        INSERT INTO GP_Info
                        SELECT
                            gp.Practice_Code,
							gp.Practice_Name,
							gp.Address_1,
							gp.Address_2,
							gp.Address_3,
							gp.Town,
							gp.County,
							gp.Postcode,
							gp.Telephone_Number,
							p.LSOA_Code,
							p.LA_Code,
							p.LSOA_Name,
							p.LA_Name,
							m.PCN_CODE,
							m.PCN_NAME,
							m.ICB_CODE,
							m.ICB_NAME
                        FROM
                            GP_Info_Temp gp
                        LEFT JOIN Mapping_Temp m
                        ON
                            m.PRACTICE_CODE = gp.Practice_Code
                        LEFT JOIN Postcode_Mapping_Temp p
                        ON
                            p.Postcode = gp.Postcode
                        WHERE gp.Status = 'ACTIVE'
                        '''

cursor.execute(populate_gp_info_table)

#Creation of combined Patient_Count table

drop_patient_count_table = '''
                            DROP TABLE IF EXISTS Patient
                            '''

cursor.execute(drop_patient_count_table)

create_patient_count_table = ''' CREATE TABLE IF NOT EXISTS Patient(
                        Practice_Code VARCHAR(6) NOT NULL,
                        Gender VARCHAR(10) NOT NULL,
                        AGE VARCHAR(4) NOT NULL,
                        Patient_Count BIGINT NOT NULL
                        )
                        '''

cursor.execute(create_patient_count_table)

populate_patient_count_table_male = '''
                            INSERT INTO Patient
                            SELECT
                                m.Practice_Code,
                                m.Gender,
                                m.Age,
                                m.Patient_Count
                            FROM Patient_Count_Male_Temp m
                            '''

cursor.execute(populate_patient_count_table_male)

populate_patient_count_table_female = '''
                            INSERT INTO Patient
                            SELECT
                                f.Practice_Code,
                                f.Gender,
                                f.Age,
                                f.Patient_Count
                            FROM Patient_Count_Female_Temp f
                            '''

cursor.execute(populate_patient_count_table_female)


#Creation of ethnicity table

drop_ethnicity_table = '''
                            DROP TABLE IF EXISTS Ethnicity
                            '''

cursor.execute(drop_ethnicity_table)

create_ethnicity_table = '''
                        CREATE TABLE IF NOT EXISTS Ethnicity(
                        LA_Code VARCHAR(10),
                        Ethnic_Group VARCHAR(10),
                        Ethnicity VARCHAR(255),
                        Count BIGINT,
                        Percent FLOAT
                        )
                        '''

cursor.execute(create_ethnicity_table)

populate_ethnicity_table = '''
                        INSERT INTO Ethnicity
                        SELECT
                            et.LA_Code,
                            egt.[Ethnic Group],
                            et.Ethnicity,
                            et.[Count],
                            et.Percent
                        FROM
                            Ethnicity_Temp et
                        LEFT JOIN Ethnic_Grouping_Temp egt
                            ON
                                egt.Ethnicity = et.Ethnicity
                        '''

cursor.execute(populate_ethnicity_table)

get_temp_table_names = '''
                    SELECT
                        name
                    FROM sqlite_master
                    WHERE
                        type='table'
                    AND
                        name LIKE '%_Temp'
                    '''

tables = cursor.execute(get_temp_table_names).fetchall()

for (table_name) in tables:
    print(f"Dropping: {table_name}")
    cursor.execute(f'DROP TABLE IF EXISTS "{table_name}";')

conn.commit()

cursor.execute("VACUUM")
conn.commit()



