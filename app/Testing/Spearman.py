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
        f.Diabetes_Percent
    FROM final f
    LEFT JOIN GP_Info gp
        ON f.Practice_Code = gp.Practice_Code
    WHERE f.PES_Diabetes IS NOT NULL
    ORDER BY f.PES_Diabetes DESC
    """

diabetes_query_without_condition = """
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
            (0.6 * 1 + 0.2 * Age_Score + 0.2 * IMD_Score_C) AS PES_Diabetes
        FROM normalised n
    )
    SELECT
        f.Practice_Code AS [Practice Code],
        PES_Diabetes,
        f.Diabetes_Percent
    FROM final f
    LEFT JOIN GP_Info gp
        ON f.Practice_Code = gp.Practice_Code
    WHERE f.PES_Diabetes IS NOT NULL
    ORDER BY f.PES_Diabetes DESC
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
        f.Obesity_Percent
    FROM final f
    LEFT JOIN GP_Info gp
        ON f.Practice_Code = gp.Practice_Code
    WHERE f.PES_Obesity IS NOT NULL
    ORDER BY f.PES_Obesity DESC
    """

obesity_query_without_condition = """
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
            (0.6 * 1 + 0.2 * Age_Score + 0.2 * IMD_Score_C) AS PES_Obesity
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

cursor.execute(diabetes_query)

rows = cursor.fetchall()
columns = [desc[0] for desc in cursor.description]

diabetes_table = pd.DataFrame(rows,columns=columns)

cursor.execute(obesity_query)

rows = cursor.fetchall()
columns = [desc[0] for desc in cursor.description]

obesity_table = pd.DataFrame(rows,columns=columns)

cursor.execute(diabetes_query_without_condition)

rows = cursor.fetchall()
columns = [desc[0] for desc in cursor.description]

diabetes_table_wo = pd.DataFrame(rows,columns=columns)

cursor.execute(obesity_query_without_condition)

rows = cursor.fetchall()
columns = [desc[0] for desc in cursor.description]

obesity_table_wo = pd.DataFrame(rows,columns=columns)

spearman_corr_obesity = obesity_table['PES_Obesity'].corr(obesity_table['Obesity_Percent'], method='spearman')

spearman_corr_diabetes = diabetes_table['PES_Diabetes'].corr(diabetes_table['Diabetes_Percent'], method='spearman')

spearman_corr_obesity_wo = obesity_table_wo['PES_Obesity'].corr(obesity_table_wo['Obesity_Percent'], method='spearman')

spearman_corr_diabetes_wo = diabetes_table_wo['PES_Diabetes'].corr(diabetes_table_wo['Diabetes_Percent'], method='spearman')

print(f'Spearman Correlation for obesity: {spearman_corr_obesity}')
print(f'Spearman Correlation for diabetes: {spearman_corr_diabetes}')
print(f'Spearman Correlation for obesity without condition in PES: {spearman_corr_obesity_wo}')
print(f'Spearman Correlation for diabetes without condition in PES: {spearman_corr_diabetes_wo}')