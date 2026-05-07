#Imports Regex lib
import re 
import sqlite3

def e2oparse (inputstring):

    database_name = 'C:\Git\E2O\SqliteDB\E2ODB_2024.sqlite3'

    conn = sqlite3.connect(database_name)
    cursor = conn.cursor()

    #Make the input string lowercase for easier processing
    lowerstring = inputstring.lower()

    #Define return object
    ret = {
        "CONDITION": "obesity",
        "AGE_MIN": 18,
        "AGE_MAX": 65,
        "DEPRIVATION_FLAG": False,
        "LA": [],
        "K": 10,
        "ETHNIC_GROUP": [],
        "GENDER": "all"
    }


    #-------------------------------------------------------------------------------------------------------------------------------
    #Add new conditions here
    if re.search(r"obesity|obese|overweight|fat",lowerstring):
        ret["CONDITION"] = "obesity"

    elif re.search(r"hypertension|bp|blood pressure|high pressure",lowerstring):
        ret["CONDITION"] = "hypertension"

    #-------------------------------------------------------------------------------------------------------------------------------

    #Checks for min and max age value
    #Check for "adult" missing as that is the default value    
    
    ages = re.search(r"(\d{1,3})\s*(?:[-–]|to|and)\s*(\d{1,3})",lowerstring)

    if ages:
        ages = sorted([int(ages.group(1)),int(ages.group(2))])
        ret["AGE_MIN"] = ages[0]
        ret["AGE_MAX"] = ages[1]

    elif re.search(r"elderly|older adult|aging|retired",lowerstring):
        ret["AGE_MIN"] = 65
        ret["AGE_MAX"] = 135
    
    elif re.search(r"child|paediatric",lowerstring):
        ret["AGE_MIN"] = 0
        ret["AGE_MAX"] = 17
    
    elif re.search(r"teen",lowerstring):
        ret["AGE_MIN"] = 12
        ret["AGE_MAX"] = 18

    #Check if deprivation is mentioned
    if re.search(r"deprived|deprivation|disadvantaged|poverty|poor",lowerstring):
        ret["DEPRIVATION_FLAG"] = True

    rows_la = cursor.execute(
        "SELECT DISTINCT LA_Name, LA_Code FROM GP_Info where LA_Name IS NOT NULL"
    ).fetchall()

    ret["LA"] = [LA_Code for LA_Name, LA_Code in rows_la if LA_Name.lower() in lowerstring]
    
    rows_eth = cursor.execute(
        "SELECT DISTINCT Ethnic_Group FROM Ethnicity where Ethnic_Group IS NOT NULL"
    ).fetchall()

    ret["ETHNIC_GROUP"] = [Ethnic_Group[0] for Ethnic_Group in rows_eth if Ethnic_Group[0].lower() in lowerstring]
    
    top_k = re.search(r"(?:top|find|show|identify|best|k\s*=)\s*(\d{1,3})",lowerstring)
    if top_k:
        ret["K"] =  int(top_k.group(1))

    males = re.search(r"\b(?:male|men|man|boys|gentlemen|males)\b",lowerstring)
    females = re.search(r"\b(?:female|women|woman|girls|ladies|females)\b", lowerstring)

    if not (males and females):
        if males:
            ret["GENDER"] = "male"
        if females:
            ret["GENDER"] = "female"

    return ret

