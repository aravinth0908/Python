# Python
check in check out ID Card


Step 1 :

Create folder structure

C:\Aravinth\
   main.py
   attendance.db
   templates (folder)
   static (folder)

C:\Users\298510\Downloads\Teams\
│   main.py
│   attendance.db
│
├── templates\
│   └── dashboard.html
│
└── static\


Step 2 :

Inside templates/, put your dashboard.html file.

Paste in html :
<!DOCTYPE html>
<html>
<head>
    <title>Attendance Dashboard</title>
</head>
<body>
    <h1>Employees</h1>
    <ul>
        {% for emp in employees %}
            <li>{{ emp.name }} ({{ emp.code }}) - {{ emp.status }}</li>
        {% endfor %}
    </ul>
</body>
</html>



Step 3 : 

	1. pip install fastapi uvicorn sqlalchemy pandas jinja2 (install fastapi)

	2. pip install uvicorn

	3. pip install openpyxl

	4. pip install fastapi uvicorn sqlalchemy jinja2 openpyxl pytz


Step 4 :

	python -m uvicorn main:app --reload

Step 5 :

	http://127.0.0.1:8000/
	http://127.0.0.1:8000/docs





