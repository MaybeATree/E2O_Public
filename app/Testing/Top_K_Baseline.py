import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
import pandas as pd


database_name = 'C:\Git\E2O\SqliteDB\E2ODB.sqlite3'

conn = sqlite3.connect(database_name)
cursor = conn.cursor()

diabetes_query = """
    WITH tab_1 AS (
        SELECT
            gp.Practice_Code,
            d.Diabetes_Percent,
            o.Obesity_Percent,
            dep.IMD_Score,
            eth.Ethnicity_Perc,
            SUM(
                CASE
                    WHEN Age = '95+' AND 65 >= 95 THEN p.Patient_Count
                    WHEN Age GLOB '[0-9]*' AND CAST(Age AS INT) BETWEEN 18 AND 65 THEN p.Patient_Count
                    ELSE 0
                END
            ) AS Age_Count,
            SUM(CASE WHEN Age = 'ALL' THEN p.Patient_Count ELSE 0 END) AS Total_Count
        FROM Gp_Info gp
        LEFT JOIN Patient p
            ON p.Practice_Code = gp.Practice_Code
        LEFT JOIN Diabetes d
            ON d.Practice_Code = gp.Practice_Code
        LEFT JOIN Obesity o
            ON o.Practice_Code = gp.Practice_Code
        LEFT JOIN Deprivation dep
            ON dep.LSOA_Code = gp.LSOA_Code
        LEFT JOIN (
            SELECT
                eth.LA_Code,
                SUM(eth.Percent) AS Ethnicity_Perc
            FROM Ethnicity eth
            GROUP BY eth.LA_Code
        ) eth
            ON eth.LA_Code = gp.LA_Code
        GROUP BY
            gp.Practice_Code,
            d.Diabetes_Percent,
            o.Obesity_Percent,
            dep.IMD_Score
    ),
    normalised AS (
        SELECT
            t.*,
            (
                (t.Diabetes_Percent - MIN(t.Diabetes_Percent) OVER ())
                /
                (MAX(t.Diabetes_Percent) OVER () - MIN(t.Diabetes_Percent) OVER ())
            ) AS Condition_D,
            (
                (t.Obesity_Percent - MIN(t.Obesity_Percent) OVER ())
                /
                (MAX(t.Obesity_Percent) OVER () - MIN(t.Obesity_Percent) OVER ())
            ) AS Condition_O,
            CAST(t.Age_Count AS FLOAT) / t.Total_Count AS Age_Perc,
            (
                (
                    CAST(t.Age_Count AS FLOAT) / t.Total_Count
                    - MIN(CAST(t.Age_Count AS FLOAT) / t.Total_Count) OVER ()
                )
                /
                (
                    MAX(CAST(t.Age_Count AS FLOAT) / t.Total_Count) OVER ()
                    - MIN(CAST(t.Age_Count AS FLOAT) / t.Total_Count) OVER ()
                )
            ) AS Age_Score,
            1 - (
                (CAST(t.IMD_Score AS FLOAT) - MIN(t.IMD_Score) OVER ())
                /
                (MAX(t.IMD_Score) OVER () - MIN(t.IMD_Score) OVER ())
            ) AS IMD_Score_C
        FROM tab_1 t
    ),
    final AS (
        SELECT
            n.*,
            (0.6 * n.Condition_D + 0.2 * Age_Score + 0.2 * IMD_Score_C) AS PES_Diabetes
        FROM normalised n
    )
    SELECT
        f.Practice_Code AS [Practice Code],
        PES_Diabetes,
        f.Diabetes_Percent,
        f.Total_Count,
        f.IMD_Score
    FROM final f
    LEFT JOIN GP_Info gp
        ON f.Practice_Code = gp.Practice_Code
    WHERE f.PES_Diabetes IS NOT NULL
    """

obesity_query = """
    WITH tab_1 AS (
        SELECT
            gp.Practice_Code,
            d.Diabetes_Percent,
            o.Obesity_Percent,
            dep.IMD_Score,
            eth.Ethnicity_Perc,
            SUM(
                CASE
                    WHEN Age = '95+' AND 65 >= 95 THEN p.Patient_Count
                    WHEN Age GLOB '[0-9]*' AND CAST(Age AS INT) BETWEEN 18 AND 65 THEN p.Patient_Count
                    ELSE 0
                END
            ) AS Age_Count,
            SUM(CASE WHEN Age = 'ALL' THEN p.Patient_Count ELSE 0 END) AS Total_Count
        FROM Gp_Info gp
        LEFT JOIN Patient p
            ON p.Practice_Code = gp.Practice_Code
        LEFT JOIN Diabetes d
            ON d.Practice_Code = gp.Practice_Code
        LEFT JOIN Obesity o
            ON o.Practice_Code = gp.Practice_Code
        LEFT JOIN Deprivation dep
            ON dep.LSOA_Code = gp.LSOA_Code
        LEFT JOIN (
            SELECT
                eth.LA_Code,
                SUM(eth.Percent) AS Ethnicity_Perc
            FROM Ethnicity eth
            GROUP BY eth.LA_Code
        ) eth
            ON eth.LA_Code = gp.LA_Code
        GROUP BY
            gp.Practice_Code,
            d.Diabetes_Percent,
            o.Obesity_Percent,
            dep.IMD_Score
    ),
    normalised AS (
        SELECT
            t.*,
            (
                (t.Diabetes_Percent - MIN(t.Diabetes_Percent) OVER ())
                /
                (MAX(t.Diabetes_Percent) OVER () - MIN(t.Diabetes_Percent) OVER ())
            ) AS Condition_D,
            (
                (t.Obesity_Percent - MIN(t.Obesity_Percent) OVER ())
                /
                (MAX(t.Obesity_Percent) OVER () - MIN(t.Obesity_Percent) OVER ())
            ) AS Condition_O,
            CAST(t.Age_Count AS FLOAT) / t.Total_Count AS Age_Perc,
            (
                (
                    CAST(t.Age_Count AS FLOAT) / t.Total_Count
                    - MIN(CAST(t.Age_Count AS FLOAT) / t.Total_Count) OVER ()
                )
                /
                (
                    MAX(CAST(t.Age_Count AS FLOAT) / t.Total_Count) OVER ()
                    - MIN(CAST(t.Age_Count AS FLOAT) / t.Total_Count) OVER ()
                )
            ) AS Age_Score,
            1 - (
                (CAST(t.IMD_Score AS FLOAT) - MIN(t.IMD_Score) OVER ())
                /
                (MAX(t.IMD_Score) OVER () - MIN(t.IMD_Score) OVER ())
            ) AS IMD_Score_C
        FROM tab_1 t
    ),
    final AS (
        SELECT
            n.*,
            (0.6 * n.Condition_O + 0.2 * Age_Score + 0.2 * IMD_Score_C) AS PES_Obesity
        FROM normalised n
    )
    SELECT
        f.Practice_Code AS [Practice Code],
        PES_Obesity,
        f.Obesity_Percent,
        f.Total_Count,
        f.IMD_Score
    FROM final f
    LEFT JOIN GP_Info gp
        ON f.Practice_Code = gp.Practice_Code
    WHERE f.PES_Obesity IS NOT NULL
    """

cursor.execute(diabetes_query)

rows = cursor.fetchall()
columns = [desc[0] for desc in cursor.description]

diabetes_table = pd.DataFrame(rows,columns=columns)

cursor.execute(obesity_query)

rows = cursor.fetchall()
columns = [desc[0] for desc in cursor.description]

obesity_table = pd.DataFrame(rows,columns=columns)

top25_mean_obesity = round(obesity_table.nlargest(25, 'PES_Obesity')['Obesity_Percent'].mean())
top25_mean_obesity_practice_size = round(obesity_table.nlargest(25, 'Total_Count')['Obesity_Percent'].mean())
top25_mean_obesity_IMD = round(obesity_table.nsmallest(25, 'IMD_Score')['Obesity_Percent'].mean())

obesity_table = obesity_table.sample(frac=1).reset_index(drop=True)

random_mean_obesity = obesity_table.sample(25)['Obesity_Percent'].mean()

print(f'Mean of top 25 random obesity prevalence: {random_mean_obesity}')
print(f'Mean of top 25 obesity prevalence: {top25_mean_obesity}')
print(f'Mean of top 25 practice size obesity prevalence: {top25_mean_obesity_practice_size}')
print(f'Mean of top 25 IMD obesity prevalence: {top25_mean_obesity_IMD}')


perc_diff_random_PES = round(((top25_mean_obesity - random_mean_obesity) / random_mean_obesity) * 100)
perc_diff_random_Size = round(((top25_mean_obesity_practice_size - random_mean_obesity) / random_mean_obesity) * 100)
perc_diff_random_IMD = round(((top25_mean_obesity_IMD - random_mean_obesity) / random_mean_obesity) * 100)

print(f'Percentage of difference compared to random for PES: {perc_diff_random_PES}')
print(f'Percentage of difference compared to random for Practice Size: {perc_diff_random_Size}')
print(f'Percentage of difference compared to random for IMD: {perc_diff_random_IMD}')

top25_mean_diabetes = round(diabetes_table.nlargest(25, 'PES_Diabetes')['Diabetes_Percent'].mean())
top25_mean_diabetes_practice_size = round(diabetes_table.nlargest(25, 'Total_Count')['Diabetes_Percent'].mean())
top25_mean_diabetes_IMD = round(diabetes_table.nsmallest(25, 'IMD_Score')['Diabetes_Percent'].mean())

diabetes_table = diabetes_table.sample(frac=1).reset_index(drop=True)

random_mean_diabetes = diabetes_table.sample(25)['Diabetes_Percent'].mean()

print(f'Mean of top 25 random diabetes prevalence: {random_mean_diabetes}')
print(f'Mean of top 25 diabetes prevalence: {top25_mean_diabetes}')
print(f'Mean of top 25 practice size diabetes prevalence: {top25_mean_diabetes_practice_size}')
print(f'Mean of top 25 IMD diabetes prevalence: {top25_mean_diabetes_IMD}')


perc_diff_random_PES = round(((top25_mean_diabetes - random_mean_diabetes) / random_mean_diabetes) * 100)
perc_diff_random_Size = round(((top25_mean_diabetes_practice_size - random_mean_diabetes) / random_mean_diabetes) * 100)
perc_diff_random_IMD = round(((top25_mean_diabetes_IMD - random_mean_diabetes) / random_mean_diabetes) * 100)
perc_diff_PES_vs_Size = round(((top25_mean_diabetes - top25_mean_diabetes_practice_size) / top25_mean_diabetes_practice_size) * 100)
perc_diff_PES_vs_IMD = round(((top25_mean_diabetes - top25_mean_diabetes_IMD) / top25_mean_diabetes_IMD) * 100)

print(f'Percentage of difference compared to random for PES: {perc_diff_random_PES}')
print(f'Percentage of difference compared to random for Practice Size: {perc_diff_random_Size}')
print(f'Percentage of difference compared to random for IMD: {perc_diff_random_IMD}')
print(f'Percentage of difference PES compared to Practice Size: {perc_diff_PES_vs_Size}')
print(f'Percentage of difference PES compared to IMD: {perc_diff_PES_vs_IMD}')