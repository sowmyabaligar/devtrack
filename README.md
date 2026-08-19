DevTrack is a minimal Django backend API for tracking engineering issues.
It uses Python OOP classes for the domain entities and JSON files for persistence instead of Django database models.

Project structure:
```text
devtrack\.venv
├── manage.py
├── README.md
├── issues.json
├── reporters.json
├── config/
│   ├── \_\_init\_\_.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── issues/
    ├── \_\_init\_\_.py
    ├── apps.py
    ├── models.py
    ├── urls.py
    └── views.py
```
Requirements:
->Python 3.10+
->Django 4.2 or later

How to run??
1. Create a devtrack folder

2. Create and activate a virtual environment
Windows CMD:
```bat
python -m venv venv
venv\\Scripts\\activate
```

3. Install django and DjangoRestFramework

4. Make the necessary changes in views.py, models.py, urls.py

5. Do "django-admin startproject config . " In the cmd prompt, this creates the config folder

6. In config/urls.py add the urls needed.

7. Start the server
```bash
python manage.py runserver
```
The API will be available at:
```text
http://127.0.0.1:8000/
```
No database migration is required because the application stores records in `issues.json` and `reporters.json`.

OOP design:
`issues/models.py` contains the complete OOP model.

BaseEntity:
`BaseEntity` is an abstract base class using `ABC` and `abstractmethod`.
It provides:
`validate()` as an abstract method
`to\_dict()` to convert an object's attributes to a dictionary
Reporter
`Reporter` inherits from `BaseEntity` and validates:
name is not empty
email contains `@`
team is not empty
Issue
`Issue` inherits from `BaseEntity` and validates:
title is not empty
status is one of `open`, `in\_progress`, `resolved`, `closed`
priority is one of `low`, `medium`, `high`, `critical`
reporter_id is provided

Priority inheritance
Two subclasses override `describe()`:
`CriticalIssue`
`LowPriorityIssue`
The POST issue endpoint selects the class based on priority:
`critical` -> `CriticalIssue`
`low` -> `LowPriorityIssue`
`medium` / `high` -> base `Issue`
This demonstrates inheritance and method overriding.

Postman testing:
Start Django first:
```bash
python manage.py runserver
```

GET All the issues listed:
http://127.0.0.1:8000/issues/issues/

Screenshot Path:  devtrack\.venv\screenshots\Get All Issues.png
 - Status code is 200


GET All the reporters listed: 
http://127.0.0.1:8000/issues/reporters/

Screenshot Path:  devtrack\.venv\screenshots\Get All Reporters.png
- 200 OK status

POST the new issue:
http://127.0.0.1:8000/issues/issues/

Screenshot Path: devtrack\.venv\screenshots\New_Issue_Created.png
- Status Code: 201 created 

POST new reporter:
http://127.0.0.1:8000/issues/reporters/

Screenshot Path: devtrack\.venv\screenshots\Created_New_Reporter.png
- Status Code: 201 created 


