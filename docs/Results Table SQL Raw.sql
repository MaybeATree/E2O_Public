WITH tab_1 AS (
	SELECT
		gp.Practice_Code,
		d.Diabetes_Percent,
		o.Obesity_Percent,
		dep.IMD_Score,
		eth.Ethnicity_Perc,
		SUM
		(
			CASE 
				WHEN Age = '95+' AND 95 >= 95 THEN p.Patient_Count
				WHEN AGE GLOB '[0-9]*' AND CAST(Age AS INT) BETWEEN 1 AND 95 THEN p.Patient_Count
				ELSE 0
			END
		) AS Age_Count,
		SUM(CASE WHEN Age = 'ALL' THEN p.Patient_Count ELSE 0 END) AS Total_Count
		
	FROM 
		Gp_Info gp
	LEFT JOIN Patient p
		ON 
			p.Practice_Code = gp.Practice_Code
	LEFT JOIN Diabetes d
		ON 
			d.Practice_Code = gp.Practice_Code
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
			WHERE Ethnic_Group IN ('White')
			GROUP BY eth.LA_Code
		) eth
		ON
			eth.LA_Code = gp.LA_Code
	GROUP BY gp.Practice_Code, d.Diabetes_Percent, o.Obesity_Percent, dep.IMD_Score
),
normalised AS (
	SELECT
		t.*,
		(
			(
				t.Diabetes_Percent 
				-
				MIN(t.Diabetes_Percent) OVER()
			) 
			/
			(
				MAX(t.Diabetes_Percent) OVER() - MIN(t.Diabetes_Percent) OVER()
			)
		) AS Condition_D,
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
	(0.5 * n.Condition_D + 0.3 * Age_Score + 0.2 * IMD_Score_C) AS PES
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
	gp.LSOA_Name AS [LSOA],
	gp.LA_Name AS [LA],
	gp.PCN_Name AS [PCN],
	gp.ICB_Name AS [ICB],
	f.Diabetes_Percent AS [% with condition],
	f.IMD_Score AS [Deprivation score],
	f.Age_Count AS [No. patients within age range],
	f.Ethnicity_Perc AS [% of patients that fall within selected ethnic group],
	CAST(ROUND(PES * 100) AS INTEGER) AS [PES Score]
FROM final f
LEFT JOIN GP_Info gp
ON
	f.Practice_Code = gp.Practice_Code
WHERE f.PES IS NOT NULL
ORDER BY f.PES DESC
	