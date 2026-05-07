import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
import pandas as pd


database_name = 'C:\Git\E2O\SqliteDB\E2ODB_2024.sqlite3'

conn = sqlite3.connect(database_name)
cursor = conn.cursor()

hypertension_query = """
    WITH tab_1 AS (
        SELECT
            gp.Practice_Code,
            h.Hypertension_Percent,
            o.Obesity_Percent,
            dep.IMD_Score,
            eth.Ethnicity_Perc,
            SUM(
                CASE
                    WHEN Age = '95+' AND 95 >= 95 THEN p.Patient_Count
                    WHEN Age GLOB '[0-9]*' AND CAST(Age AS INT) BETWEEN 18 AND 95 THEN p.Patient_Count
                    ELSE 0
                END
            ) AS Age_Count,
            SUM(CASE WHEN Age = 'ALL' THEN p.Patient_Count ELSE 0 END) AS Total_Count
        FROM Gp_Info gp
        LEFT JOIN Patient p
            ON p.Practice_Code = gp.Practice_Code
        LEFT JOIN Hypertension h
            ON h.Practice_Code = gp.Practice_Code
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
            h.Hypertension_Percent,
            o.Obesity_Percent,
            dep.IMD_Score
    ),
    normalised AS (
        SELECT
            t.*,
            (
                (t.Hypertension_Percent - MIN(t.Hypertension_Percent) OVER ())
                /
                (MAX(t.Hypertension_Percent) OVER () - MIN(t.Hypertension_Percent) OVER ())
            ) AS Condition_H,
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
            (0.6 * n.Condition_H + 0.2 * Age_Score + 0.2 * IMD_Score_C) AS PES_Hypertension
        FROM normalised n
    )
    SELECT
        f.Practice_Code AS [Practice Code],
        PES_Hypertension,
        f.Hypertension_Percent
    FROM final f
    LEFT JOIN GP_Info gp
        ON f.Practice_Code = gp.Practice_Code
    WHERE f.PES_Hypertension IS NOT NULL
    ORDER BY f.PES_Hypertension DESC
    """

obesity_query = """
    WITH tab_1 AS (
        SELECT
            gp.Practice_Code,
            h.Hypertension_Percent,
            o.Obesity_Percent,
            dep.IMD_Score,
            eth.Ethnicity_Perc,
            SUM(
                CASE
                    WHEN Age = '95+' AND 95 >= 95 THEN p.Patient_Count
                    WHEN Age GLOB '[0-9]*' AND CAST(Age AS INT) BETWEEN 18 AND 95 THEN p.Patient_Count
                    ELSE 0
                END
            ) AS Age_Count,
            SUM(CASE WHEN Age = 'ALL' THEN p.Patient_Count ELSE 0 END) AS Total_Count
        FROM Gp_Info gp
        LEFT JOIN Patient p
            ON p.Practice_Code = gp.Practice_Code
        LEFT JOIN Hypertension h
            ON h.Practice_Code = gp.Practice_Code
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
            h.Hypertension_Percent,
            o.Obesity_Percent,
            dep.IMD_Score
    ),
    normalised AS (
        SELECT
            t.*,
            (
                (t.Hypertension_Percent - MIN(t.Hypertension_Percent) OVER ())
                /
                (MAX(t.Hypertension_Percent) OVER () - MIN(t.Hypertension_Percent) OVER ())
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
        f.Obesity_Percent
    FROM final f
    LEFT JOIN GP_Info gp
        ON f.Practice_Code = gp.Practice_Code
    WHERE f.PES_Obesity IS NOT NULL
    ORDER BY f.PES_Obesity DESC
    """

cursor.execute(hypertension_query)

rows = cursor.fetchall()
columns = [desc[0] for desc in cursor.description]

hypertension_table = pd.DataFrame(rows,columns=columns)

cursor.execute(obesity_query)

rows = cursor.fetchall()
columns = [desc[0] for desc in cursor.description]

obesity_table = pd.DataFrame(rows,columns=columns)

top25_mean_obesity = round(obesity_table.nlargest(25, 'PES_Obesity')['Obesity_Percent'].mean())

print(f'Mean of top 25 obesity prevalence: {top25_mean_obesity}')

for x in range(5):
    obesity_table = obesity_table.sample(frac=1).reset_index(drop=True)

    random_mean_obesity = obesity_table.sample(25)['Obesity_Percent'].mean()
    perc_diff = round(((top25_mean_obesity - random_mean_obesity) / random_mean_obesity) * 100)
    print(f'Test {x+1} difference for obesity: {perc_diff}')

top25_mean_hypertension = round(hypertension_table.nlargest(25, 'PES_Hypertension')['Hypertension_Percent'].mean())

print(f'Mean of top 25 hypertension prevalence: {top25_mean_hypertension}')

for x in range(5):
    hypertension_table = hypertension_table.sample(frac=1).reset_index(drop=True)

    random_mean_hypertension = hypertension_table.sample(25)['Hypertension_Percent'].mean()
    perc_diff = round(((top25_mean_hypertension - random_mean_hypertension) / random_mean_hypertension) * 100)
    print(f'Test {x+1} difference for hypertension: {perc_diff}')
