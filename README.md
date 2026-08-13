# MacroFit — Calorie & Nutrition Tracker

MacroFit is a full-stack **DBMS project** for tracking calories, meals, nutrition, exercise, weight, and personal fitness goals.

It uses **Python Flask** for the backend, **MySQL** for data storage, and **HTML/CSS/JavaScript + Bootstrap** for the web interface.

## ✨ Features

- 🔐 User registration and login
- 🔒 Password hashing and session-based authentication
- 📊 Personal dashboard
- 🍱 Breakfast, lunch, dinner, and snack logging
- 🥗 Food and nutrition database
- 🔢 Automatic calorie and macronutrient calculation
- 🎯 Personalized calorie and macro goals
- ⚖️ Weight history tracking
- 🏋️ Exercise and calories-burned tracking
- 📈 Nutrition and weight analytics with Chart.js
- 🗄️ MySQL relational database
- 🔗 Primary keys, foreign keys, and constraints
- ✏️ CRUD operations
- 🔍 JOIN, GROUP BY, ORDER BY, WHERE, and aggregate queries
- 👁️ MySQL views
- ⚙️ Stored procedures
- 🔄 MySQL triggers
- 📱 Responsive Bootstrap UI

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| UI | Bootstrap 5 |
| Charts | Chart.js |
| Backend | Python + Flask |
| Database | MySQL |
| Driver | mysql-connector-python |
| Configuration | python-dotenv |
| Authentication | Werkzeug password hashing |
| Version Control | Git + GitHub |

## 🗃️ Database Design

MacroFit uses these **9 main tables**:

1. `Users`
2. `Foods`
3. `Nutrition`
4. `Meals`
5. `MealItems`
6. `Goals`
7. `WeightHistory`
8. `Exercise`
9. `DailySummary`

### Main relationships

```text
Users
 ├──< Meals
 │     └──< MealItems >── Foods ── Nutrition
 │
 ├──< Goals
 ├──< WeightHistory
 ├──< Exercise
 └──< DailySummary
```

## 📁 Project Structure

```text
MacroFit/
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
├── database/
│   └── macrofit.sql
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── meals.html
│   ├── foods.html
│   ├── goals.html
│   ├── weight.html
│   ├── exercise.html
│   └── reports.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── script.js
```

## ⚙️ Requirements

- Python 3.10+ recommended
- MySQL Server 8.x
- MySQL Workbench (optional but useful)
- Git

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/bsrebel812-design/MacroFit.git
cd MacroFit
```

### 2. Create a virtual environment (recommended)

Windows:

```bash
python -m venv venv
venv\\Scripts\\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 🗄️ MySQL Database Setup

Open MySQL Workbench and run the complete file:

```text
database/macrofit.sql
```

Then verify:

```sql
USE macrofit;
SHOW TABLES;
```

The SQL file creates the database, 9 tables, constraints, sample food data, views, stored procedures, and triggers.

## 🔐 Environment Variables

Create a `.env` file in the project root:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=macrofit
```

The repository includes `.env.example` as a safe template.

**Never commit your real MySQL password, API keys, or other secrets to GitHub.** The `.gitignore` file excludes `.env` from Git.

If a real password was ever committed to a public repository, change that password immediately and remove the secret from the repository history.

## ▶️ Run the Application

After creating `.env` and importing the database:

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## 🧭 Main Pages

- **Login/Register** — account creation and authentication
- **Dashboard** — calories, macros, exercise, and today's meals
- **Meals** — log and delete meal items
- **Foods** — manage food and nutrition records
- **Goals** — set calorie, macro, and target-weight goals
- **Weight** — record weight history
- **Exercise** — record exercise and calories burned
- **Reports** — nutrition and weight charts

## 🧮 Calorie Calculation

```text
Total Calories = Calories per serving × Quantity
```

The same approach is used for protein, carbohydrates, and fat.

## 🧑‍💻 DBMS Concepts Demonstrated

### DDL

- `CREATE DATABASE`
- `CREATE TABLE`
- `CREATE VIEW`
- `CREATE PROCEDURE`
- `CREATE TRIGGER`

### DML

- `INSERT`
- `SELECT`
- `UPDATE`
- `DELETE`

### Constraints

- Primary Key
- Foreign Key
- `NOT NULL`
- `UNIQUE`
- `CHECK`

### Queries

- `JOIN`
- `GROUP BY`
- `ORDER BY`
- `WHERE`
- Aggregate functions such as `SUM()` and `AVG()`

## 🔒 Security

- Passwords are hashed with Werkzeug.
- SQL operations use parameterized queries.
- Database credentials are loaded from `.env`.
- `.env` is excluded from Git.

For production deployment, add stronger secret management, CSRF protection, secure cookies, HTTPS, and additional validation.



## 🔮 Future Scope

- Mobile application
- Admin dashboard
- Food search and filtering
- Barcode scanning
- Personalized meal recommendations
- More advanced nutrition analytics
- Password recovery
- REST API
- Cloud deployment

## 👨‍💻 Author

**Shuvo Biswas**  
Daffodil International University  
Department of Computer Science and Engineering

## Contribution

**Abu Sayed Omi**
Daffodil International University  
Department of Computer Science and Engineering

**Sabikun Nahar Auntu**
Daffodil International University  
Department of Computer Science and Engineering

## 📄 License

Educational/university project.
