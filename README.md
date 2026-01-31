# 👨‍🍳 LunchVote API

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-6.0.1-green?logo=django)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/DRF-3.16-red?logo=django)](https://www.django-rest-framework.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-blue?logo=postgresql)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-ready-blue?logo=docker)](https://www.docker.com/)

Simple Django REST API for employee lunch place voting and menu management.

---

## 🚀 Features
- 🔑 JWT authentication  
- 📖 API documentation (Swagger): `/api/docs/swagger/`
- 🏢 Creating restaurants (admin only)
- 👥 Creating employees and service accounts (admin only)
- 🥘 Uploading menus for restaurants (service accounts only)
- 🗓 Getting current day menu
- 🗳️ Voting for today's restaurant menu (non-service accounts only)
- 🗳 Getting voting results for the current day

---

## 🛠 Installation

### 1. Local installation (via GitHub)

1. Install **PostgreSQL** and create a database.  
2. Clone the repository:
   ```bash
   git clone https://github.com/Kostenikov/py-inforce-python-task.git
   cd py-inforce-python-task
   ```
3. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux / Mac
   venv\Scripts\activate    # Windows
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Create your own `.env` file based on **.env.sample**.  
6. Run migrations:
   ```bash
   python manage.py migrate
   ```
7. Start the development server:
   ```bash
   python manage.py runserver
   ```

---

### 2. Run with Docker

1. Make sure **Docker** is installed.  
2. Build and run containers:
   ```bash
   docker-compose up --build
   ```
3. Creating superuser:
   ```bash
   docker ps  # check running container ID
   docker exec -it <container_id> sh
   python manage.py createsuperuser
   ```
4. For running existing tests:
    ```bash
   pytest # same in docker
   ```

---

## 🔐 Getting Access

Start by creating a superuser using the `python manage.py createsuperuser` command.  
After that, you can register users or service accounts and perform other actions through the API.  

1. Register a new user or service account for other actions:  
   ```
   POST /api/accounts/register/
   ```
2. Get access token:  
   ```
   POST /api/accounts/token/
   ```
3. All API actions can also be explored and tested interactively in the Swagger documentation: `/api/docs/swagger/`

---
