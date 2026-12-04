from flask import Flask,request,render_template,redirect,session

from db_config import get_database_connection

#create flask application
app = Flask(__name__)

app.secret_key='student_task_manager'

#login route
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        connection = get_database_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT * FROM users
            WHERE username=%s AND password=%s
        """

        cursor.execute(query, (username, password))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user:
            session['user_id'] = user['user_id']
            session['full_name'] = user['full_name']

            return redirect('/')

        else:
            return render_template(
                'login.html',
                error='Invalid username or password'
            )

    # IMPORTANT: Keep this outside the POST condition
    return render_template('login.html', error=None)

#logout route
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')
        
@app.route('/')
def home():

    connection = get_database_connection()

    cursor = connection.cursor()

    cursor.execute("SELECT  COUNT(*) FROM students")

    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tasks")

    total_tasks=cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM attendance")

    total_attendance=cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM student_tasks")

    total_assignments=cursor.fetchone()[0]

    cursor.close()

    connection.close()

    # load dashboard page
    return render_template(
        'index.html',
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments
    )
    


# Add Student Page
@app.route('/add_student/',methods=['GET','POST'])
def add_student():

    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['Gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        connection = get_database_connection()

        cursor = connection.cursor()

        query = """
            INSERT INTO students(
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                admission_date
            )
            VALUES(%s,%s,%s,%s,%s,%s,CURDATE())
        """

        cursor.execute(
            query,
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
            )
        )

        connection.commit()

        cursor.close()

        connection.close()

        return redirect('/students')

    return render_template('add_student.html')


# All Students Page
@app.route('/students')
def students():

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM students"

    cursor.execute(query)

    student_list = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        'students.html',
        students=student_list
    )


# Edit Student Page
@app.route('/edit_student/<int:students_id>',methods=['GET','POST'])
def edit_student(students_id):

    #Create database connection 
    connection=get_database_connection()

    #create cursor object
    cursor=connection.cursor(dictionary=True)

    #check form  subbmission
    if request.method=='POST':

        #get form data
        first_name=request.form['first_name']
        last_name=request.form['last_name']
        gender=request.form['Gender']
        mobile_number=request.form['mobile_number']
        email=request.form['email']
        course_name=request.form['course_name']

        #SQL update query
        query="""
            UPDATE students
            SET
                first_name=%s,
                last_name=%s,
                gender=%s,
                mobile_number=%s,
                email=%s,
                course_name=%s
            WHERE students_id=%s
        """

        #execute query
        cursor.execute(
            query,
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                students_id
            )
        )

        #save changes
        connection.commit()

        #close connectoin
        cursor.close()

        connection.close()

        return redirect('/students')

    #fetch existing student data
    query="""
        SELECT*FROM students WHERE students_id=%s
    """

    #execute query
    cursor.execute(query, (students_id,))

    #fetch single student
    student=cursor.fetchone()

    #close database connection
    cursor.close()

    connection.close()

    #load edit page
    return render_template(
        'edit_student.html',
        student=student
    )

#Delete student
@app.route('/delete_student/<int:students_id>')
def delete_student(students_id):

    #create database connection
    connection =get_database_connection()

    #create cursor object
    cursor =connection.cursor()

    #SQL delete query
    query="""
        Delete FROM students WHERE students_id=%s
    """

    #execute query
    cursor.execute(query, (students_id,))

    #save changes
    connection.commit()

    #close connection
    cursor.close()

    connection.close()

    #redirect to student list page
    return redirect('/students')
    


#Attendance page
@app.route('/attendance',methods=['GET','POST'])
def attendance():

    #  create database connection
    connection=get_database_connection()

    #create cursor object
    cursor=connection.cursor(dictionary=True)

    # save attendance details from the attendance form
    if request.method=='POST':

        # get form data
        students_id=request.form['students_id']
        attendance_date=request.form['attendance_date']
        attendance_status=request.form['attendance_status']
        remarks=request.form['remarks']

        # SQL insert query
        query="""
            INSERT INTO attendance
            (
                students_id,
                attendance_date,
                attendance_status,
                remarks
            )
            VALUES
            (%s,%s,%s,%s)
        """

        # execute query
        cursor.execute(
            query,
            (
                students_id,
                attendance_date,
                attendance_status,
                remarks
            )
        )

        #save changes
        connection.commit()

        # redirect to attendance page
        return redirect('/attendance')

    # fetch all students
    query="""
        SELECT*
        FROM students
        ORDER BY first_name ASC
    """

    cursor.execute(query)

    # fetch students 
    student_list=cursor.fetchall()

    #close connection
    cursor.close()
    connection.close()

    # load page
    return render_template(
        'attendance.html',
        students=student_list
    )

# Attendance report page
@app.route('/attendance_report')
def attendance_report():

    #create database connection
    connection=get_database_connection()

    #create cursor object
    cursor=connection.cursor(dictionary=True)

    # SQL query with INNER JOIN 
    query="""
        SELECT

            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remarks,

            students.first_name,
            students.last_name,
            students.course_name

        FROM attendance

        INNER JOIN students
            ON attendance.students_id=students.students_id

        ORDER BY attendance.attendance_id DESC            
    """

    # EXECUTE QUERY
    cursor.execute(query)

    # fetch records
    attendance_list=cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    # page load
    return render_template(
        'attendance_report.html',
        attendance_records=attendance_list
    )


# Add tasks page
@app.route('/add_task',methods=['GET', 'POST']) 
def add_task():

    #save task
    if request.method=='POST':

        # get form data
        task_name=request.form['task_name']
        task_description=request.form['task_description']
        due_date=request.form['due_date']
        maximum_marks=request.form['maximum_marks']

        # create database connection
        connection=get_database_connection()

        # create cursor object
        cursor=connection.cursor()

        # SQL INSERT query
        query="""
            INSERT INTO tasks
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
            VALUES
            (%s,%s,%s,%s)
        """

        # execute query
        cursor.execute(
            query,
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
        )

        # save changes
        connection.commit()

        # close connection
        cursor.close()

        connection.close()

        return redirect('/tasks')

    return render_template('add_task.html')



# task list page
@app.route('/tasks')
def tasks():

    # create database connection
    connection=get_database_connection()

    # craete corsor object
    cursor=connection.cursor(dictionary=True)

    # SQL query to retrives all tasks
    query="""
        SELECT*FROM tasks
        ORDER BY task_id DESC
    """

    cursor.execute(query)

    # FETCH tasks list
    task_list=cursor.fetchall()

    # close connection
    cursor.close()

    connection.close()

    #load page
    return render_template(
        'tasks.html',
        tasks=task_list
    )


# assign task to student
@app.route('/assign_task', methods=['GET','POST'])
def assign_task():

    # create database connection
    connection=get_database_connection()

    # create cursor object
    cursor=connection.cursor(dictionary=True)

    # save Assignment
    if request.method=='POST':

        # get form data
        students_id=request.form['students_id']
        task_id=request.form['task_id']
        submission_status=request.form['submission_status']
        marks_obtained=request.form['marks_obtained']
        remarks=request.form['remarks']

        #  SQL INSERT query
        query="""
            INSERT INTO student_tasks
            (
                students_id,
                task_id,
                submission_status,
                marks_obtained,
                submission_date,
                remarks
            )
            VALUES
            (%s,%s,%s,%s,CURDATE(),%s)
        """

        cursor.execute(
            query,
            (
                students_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks
            )
        )

        # save changes
        connection.commit()

        # redirect page to the student tasks report page
        return redirect('/student_tasks')

    # fetch students list
    cursor.execute("""
        SELECT*FROM students
        ORDER BY first_name ASC
    """) 

    student_list=cursor.fetchall()

    # fetch tasks list
    cursor.execute("""
        SELECT*FROM tasks
        ORDER BY task_name ASC
    """)

    task_list=cursor.fetchall()

    # connection close
    cursor.close()

    connection.close()

    # load page
    return render_template(
        'assign_task.html',
        students=student_list,
        tasks=task_list
    )


# Student Tasks Report Page
@app.route('/student_tasks')
def student_tasks():

    # create database connection
    connection=get_database_connection()

    cursor=connection.cursor(dictionary=True)

    # SQL query with multiple joins 
    query="""
        SELECT 

            student_tasks.student_task_id,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            student_tasks.submission_date,
            student_tasks.remarks,

            students.first_name,
            students.last_name,

            tasks.task_name,
            tasks.maximum_marks

        FROM student_tasks

        INNER JOIN students
            ON student_tasks.students_id=students.students_id

        INNER JOIN tasks
            ON student_tasks.task_id=tasks.task_id

        ORDER BY student_tasks.student_task_id DESC

    """

    # execute query
    cursor.execute(query)

    #fetch assignment records
    task_records=cursor.fetchall()

    # close connection
    cursor.close()

    connection.close()

    # load page
    return render_template(
        'student_tasks.html',
        task_records=task_records
        
    )

#attendance summary page
@app.route('/attendance_summary')
def attendance_summary():

    #craete database connection
    connection=get_database_connection()

    #create cursor object
    cursor=connection.cursor(dictionary=True)

    #sql summary query
    query="""
        SELECT

            attendance_date,

            COUNT(attendance_id) AS total_records,

            SUM(
                CASE
                    WHEN attendance_status='Present'
                    THEN 1
                    ELSE 0
                END
            ) AS total_present,

            SUM(
                CASE
                    WHEN attendance_status='Absent'
                    THEN 1
                    ELSE 0
                END
            ) AS total_absent,

            SUM(
                CASE
                    WHEN attendance_status='leave'
                    THEN 1
                    ELSE 0
                END
            ) AS total_leave

        FROM attendance

        GROUP BY attendance_date

        ORDER BY attendance_date DESC

    """

    # execute query
    cursor.execute(query)

    #fetch attendance
    attendance_summary_records=cursor.fetchall()
    
    # close connection
    cursor.close()
    
    connection.close()
    

    return render_template(
        'attendance_summary.html',
        attendance_summary_records=attendance_summary_records
    )


@app.route('/performance_report')
def performance_report():


    #create database connection
    connection=get_database_connection()

    # create cursor object
    cursor=connection.cursor(dictionary=True)

    # SQl query with GROUP BY and aggrigate functions
    query="""
        SELECT

            students.students_id,
            students.first_name,
            students.last_name,
            students.course_name,

            COUNT(student_tasks.student_task_id) AS total_tasks,

            SUM(student_tasks.marks_obtained) AS total_marks,

            AVG(student_tasks.marks_obtained) AS average_marks,

            SUM(
                CASE
                    WHEN student_tasks.submission_status='Submitted'
                    THEN 1
                    ELSE 0
                END
            ) AS submitted_tasks

        FROM students

        LEFT JOIN student_tasks
            ON students.students_id=student_tasks.students_id

        GROUP BY
            students.students_id,
            students.first_name,
            students.last_name,
            students.course_name

        ORDER BY total_marks DESC

    """

    cursor.execute(query)

    # fetch report data
    performance_records=cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        'performance_report.html',
        performance_records=performance_records

    )

if __name__ == '__main__':
    app.run(debug = True)