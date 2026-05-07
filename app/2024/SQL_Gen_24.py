
def querybuilder(filters):

    la_filter_sql = ''
    eth_filter_sql = ''
    deprivation_col_sql = ''
    deprivation_score_sql = '1'
    gender_sql = ''
    eth_col_sql = ''
    
    condition_weight = 0.6
    age_band_weight = 0.25
    deprivation_weight = 0.15

    age_min = filters["AGE_MIN"]
    age_max = filters["AGE_MAX"]
    top_k = f'LIMIT {filters["K"]}'
    gender = filters["GENDER"].upper()

    if age_max > 94:
        age_max = 95

    #-------------------------------------------------------------------------------------------------------------------------------
    #AMEND CONDITION VARIABLES HERE
        
    if filters["CONDITION"] == 'obesity':
        condition_score_sql = "Condition_O"
        condition_perc_sql = "Obesity_Percent"
    elif filters["CONDITION"] == 'hypertension':
        condition_score_sql = "Condition_H"
        condition_perc_sql = "Hypertension_Percent"
    #-------------------------------------------------------------------------------------------------------------------------------
        
    if filters["LA"]:
        la_list = ",".join(f"'{i}'" for i in filters["LA"])
        la_filter_sql = f"AND gp.LA_Code IN ({la_list})"

    if filters["ETHNIC_GROUP"]:
        eth_list = ",".join(f"'{i}'" for i in filters["ETHNIC_GROUP"])
        eth_filter_sql = f"WHERE Ethnic_Group IN ({eth_list})"
        eth_col_sql = f'ROUND(f.Ethnicity_Perc,2) AS [% of patients that fall within selected ethnic group],'

    if filters["DEPRIVATION_FLAG"] is True:
        deprivation_col_sql = "f.IMD_Score AS [Deprivation score],"
        deprivation_score_sql = 'IMD_Score_C'

    if gender != 'ALL':
        gender_sql = f"WHERE p.Gender = '{gender}'"

    results_query = f"""
                WITH tab_1 AS (
                    SELECT
                        gp.Practice_Code,
                        h.Hypertension_Percent,
                        o.Obesity_Percent,
                        dep.IMD_Score,
                        eth.Ethnicity_Perc,
                        SUM
                        (
                            CASE 
                                WHEN Age = '95+' AND {age_max} >= 95 THEN p.Patient_Count
                                WHEN AGE GLOB '[0-9]*' AND CAST(Age AS INT) BETWEEN {age_min} AND {age_max} THEN p.Patient_Count
                                ELSE 0
                            END
                        ) AS Age_Count,
                        SUM(CASE WHEN Age = 'ALL' THEN p.Patient_Count ELSE 0 END) AS Total_Count
                        
                    FROM 
                        Gp_Info gp
                    LEFT JOIN Patient p
                        ON 
                            p.Practice_Code = gp.Practice_Code
                    LEFT JOIN Hypertension h
                        ON 
                            h.Practice_Code = gp.Practice_Code
                    LEFT JOIN Obesity o
                        ON
                            o.Practice_Code = gp.Practice_Code
                    LEFT JOIN Deprivation dep
                        ON
                            dep.LSOA_Code = gp.LSOA_Code
                    LEFT JOIN
                        (
                            SELECT
                                eth.LA_Code,
                                SUM(eth.Percent) AS Ethnicity_Perc
                            FROM
                                Ethnicity eth
                            {eth_filter_sql}
                            GROUP BY eth.LA_Code
                        ) eth
                        ON
                            eth.LA_Code = gp.LA_Code
                    {gender_sql}
                    GROUP BY gp.Practice_Code, h.Hypertension_Percent, o.Obesity_Percent, dep.IMD_Score
                ),
                normalised AS (
                    SELECT
                        t.*,
                        (
                            (
                                t.Hypertension_Percent 
                                -
                                MIN(t.Hypertension_Percent) OVER()
                            ) 
                            /
                            (
                                MAX(t.Hypertension_Percent) OVER() - MIN(t.Hypertension_Percent) OVER()
                            )
                        ) AS Condition_H,
                        (
                            (
                                t.Obesity_Percent 
                                -
                                MIN(t.Obesity_Percent) OVER()
                            ) 
                            /
                            (
                                MAX(t.Obesity_Percent) OVER() - MIN(t.Obesity_Percent) OVER()
                            )
                        ) AS Condition_O,
                        CAST(t.Age_Count AS FLOAT) / t.Total_Count AS Age_Perc,
                        (
                            (
                                CAST(t.Age_Count AS FLOAT) / t.Total_Count
                                -
                                MIN(CAST(t.Age_Count AS FLOAT) / t.Total_Count) OVER()
                            ) 
                            /
                            (
                                MAX(CAST(t.Age_Count AS FLOAT) / t.Total_Count) OVER() - MIN(CAST(t.Age_Count AS FLOAT) / t.Total_Count) OVER()
                            )
                        ) AS Age_Score,
                        1 - (
                            (
                                CAST(t.IMD_Score AS FLOAT)
                                -
                                MIN(t.IMD_Score) OVER()
                            ) 
                            /
                            (
                                MAX(t.IMD_Score) OVER() - MIN(t.IMD_Score) OVER()
                            )
                        ) AS IMD_Score_C
                    FROM tab_1 t
                ),
                final AS(
                SELECT
                    n.*,
                    ({condition_weight} * n.{condition_score_sql} + {age_band_weight} * Age_Score + {deprivation_weight} * {deprivation_score_sql}) AS PES
                FROM normalised n
                )
                SELECT
                    f.Practice_Code AS [Practice Code],
                    gp.Practice_Name AS [Practice],
                    (
                        COALESCE(Address_1,' ') || CASE WHEN Address_1 IS NOT NULL THEN ', ' ELSE '' END || 
                        COALESCE(Address_2,' ') || CASE WHEN Address_2 IS NOT NULL THEN ', ' ELSE '' END || 
                        COALESCE(Address_3,' ') || CASE WHEN Address_3 IS NOT NULL THEN ', ' ELSE '' END || 
                        COALESCE(Town,' ')
                    ) AS Address,
                    gp.Postcode,
                    gp.Telephone_Number AS [Phone Number],
                    CAST(ROUND(PES * 100) AS INTEGER) AS [PES Score],
                    ROUND(f.{condition_perc_sql},2) AS [% with condition],
                    {deprivation_col_sql}
                    f.Age_Count AS [No. patients within age range],
                    {eth_col_sql}
                    gp.LSOA_Name AS [LSOA],
                    gp.LA_Name AS [LA],
                    gp.PCN_Name AS [PCN],
                    gp.ICB_Name AS [ICB]
                    
                FROM final f
                LEFT JOIN GP_Info gp
                ON
                    f.Practice_Code = gp.Practice_Code
                WHERE f.PES IS NOT NULL {la_filter_sql}
                ORDER BY f.PES DESC
                {top_k}
                """
    
    return results_query