# Building Occupation (Flask)

## Setup

- Create and activate a virtualenv
- Install deps:

```
pip install -r requirements.txt
```

- Create a .env from example and adjust values:

```
cp .env.example .env
```

- Initialize DB and create first user:

```
flask --app wsgi db init
flask --app wsgi db migrate -m "init"
flask --app wsgi db upgrade
flask --app wsgi create-user you@example.com
```

## Run

```
flask --app wsgi run
```

Login at /auth/login

## Next

- CSV upload for cell mapping
- API ingestion for memberships and room numbers
- Improved building layout renderer with sides, corridors, merged cells
