import mysql.connector

def get_database_connection():

    connection = mysql.connector.connect(

        host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        user = "8zkK4y4o4Uu1GD9.root",
        password = "Pyz1KRbqKfbUgnd6",
        database = "student_task_manager"

    )

    return connection