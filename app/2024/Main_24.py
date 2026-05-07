import Parser_24 as p
import SQL_Gen_24 as sqg
import gradio as gr
import pandas as pd
import google.genai as ai
import os
import sqlite3

database_name = 'C:\Git\E2O\SqliteDB\E2ODB_2024.sqlite3'
client = ai.Client(api_key="AIzaSyDrb8FKujjQ0rRFcYcOsVELfRh5Yi0wN5c")



def get_results(user_request):

    conn = sqlite3.connect(database_name)
    cursor = conn.cursor()

    results_query = sqg.querybuilder(p.e2oparse(user_request))

    cursor.execute(results_query)

    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    table = pd.DataFrame(rows,columns=columns)

    table_json = table.to_json(orient="records", indent=2)


    #UPDATE PROMPT HERE
    #--------------------------------------------------------------------------------------------------------------------------------------------------------------------
    prompt = f"""
        A user has given me this request: {user_request}

        This is the results table I made:
        {table_json}

        Can you give me a short clean summary of the results and explaing the scoring to the user, mentioning the top ranking site and why it scored high.
        The scoring system is the PES score column which is calculated by taking normalised values for the condition (obesity or hypertension based on used request), 
        deprivation if deprivation is mentioned in the user request and the percent of eligible participants within the age range. 
        These are then added together with weighting.
        The normalisation function is:
        (value - MIN(value)) / (MAX(value) - MIN(value))
        The weightings are:
        Condition - 0.5
        Participants - 0.3
        Deprivation - 0.2 if selected

        Don't try to make the table. Just text is fine
    """
    #--------------------------------------------------------------------------------------------------------------------------------------------------------------------

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=prompt
        )
    except Exception:
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
        except Exception:
            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt
            )

    return table, response.text

with gr.Blocks(title="E2O - GP Practice Finder") as demo:
    user_input = gr.Textbox(label="Enter your request")
    submit_btn = gr.Button("Search", variant="primary")
    results_tbl = gr.DataFrame(label="Results Table")
    ai_summary = gr.Textbox(label="AI Summary")

    submit_btn.click(
        fn=get_results,
        inputs=user_input,
        outputs=[results_tbl,ai_summary]
    )

    user_input.submit(
        fn=get_results,
        inputs=user_input,
        outputs=[results_tbl,ai_summary]
    )

demo.launch()