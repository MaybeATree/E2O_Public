# E2O

GitHub repository for my final year project, creating an open data AI chatbot to aid in finding clinical trial participants. The solution will convert natural-language to filters using a parser to convert user prompt into a set of eligibility and outreach filters. Using open data from the NHS, joining practice level data, linking it to demography and health indicators to find participants using the eligibility and outreach filters. A score will be given to practices that fall within the filters and displayed to the user explaining the scores. A chatbot interface will return a ranked table and csv to the user.



Datasets:

Data: Patients registered at a GP practice (Patient counts for each practice, split by demographic)
Source: https://digital.nhs.uk/data-and-information/publications/statistical/patients-registered-at-a-gp-practice/april-2025
Date: April 2025
License: Open Government Licence v3.0 (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)
Location: /data\_raw

Data: QOF Achievements and Prevalence 2024-2025 (Practice level condition information including obesity and diabetes)
Source: https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2024-25
Date: March 2025
License: Open Government Licence v3.0 (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)
Location: /data\_raw

Data: Adult obesity indicators from OHID Fingertips (Local authority level obesity indicators)
Source 1: https://fingertips.phe.org.uk/search/obesity
Source 2: https://fingertips.phe.org.uk/search/Obese%20Adults
Date: 2025
License: Open Government Licence v3.0 (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)
Location: /data\_raw

Data: Indices of Multiple Deprivation (IMD) 2025 at LSOA level (Deprivation data by LSOA)
Source 1: https://www.gov.uk/government/statistics/english-indices-of-deprivation-2025
Source 2: https://assets.publishing.service.gov.uk/media/68ff5b6bd81972ecd2df5d93/File\_1\_IoD2025\_Index\_of\_Multiple\_Deprivation.xlsx
Source 3: https://deprivation.communities.gov.uk/download-all
Date: 2025
License: Open Government Licence v3.0 (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)
Location: /data\_raw

Data: Census 2021 Ethnic group (Ethnicity data by LSOA)
Source 1: https://www.nomisweb.co.uk/datasets/c2021ts021
Source 2: https://www.ons.gov.uk/peoplepopulationandcommunity/culturalidentity/ethnicity/bulletins/ethnicgroupenglandandwales/census2021
Date: 2021
License: Open Government Licence v3.0 (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)
Location: /data\_raw

Data: NHS ODS data search
Source 1: https://www.odsdatasearchandexport.nhs.uk/
Source 2: https://digital.nhs.uk/services/organisation-data-service
Date: 2025
License: Open Government Licence v3.0 (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)
Location: /data\_raw

