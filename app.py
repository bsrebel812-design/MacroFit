from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db

app = Flask(__name__)
app.secret_key = "macrofit-dev-secret-change-this"

def logged_in():
    return "user_id" in session

@app.route("/")
def index():
    return redirect(url_for("dashboard" if logged_in() else "login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        age = request.form.get("age") or None
        gender = request.form.get("gender") or None
        height = request.form.get("height") or None
        weight = request.form.get("weight") or None
        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT UserID FROM Users WHERE Email=%s", (email,))
        if cur.fetchone():
            flash("Email already registered.")
            return redirect(url_for("register"))
        cur.execute("""INSERT INTO Users
            (Name, Email, Password, Age, Gender, Height, CurrentWeight)
            VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            (name, email, generate_password_hash(password), age, gender, height, weight))
        db.commit()
        user_id = cur.lastrowid
        cur.execute("""INSERT INTO Goals
            (UserID, DailyCalories, ProteinGoal, CarbsGoal, FatGoal, TargetWeight)
            VALUES (%s, 2000, 100, 250, 65, %s)""", (user_id, weight or 70))
        db.commit()
        cur.close(); db.close()
        flash("Registration successful. Please login.")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        db = get_db(); cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM Users WHERE Email=%s", (email,))
        user = cur.fetchone()
        cur.close(); db.close()
        if user and check_password_hash(user["Password"], password):
            session["user_id"] = user["UserID"]
            session["user_name"] = user["Name"]
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

def dashboard_data(user_id):
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM Users WHERE UserID=%s", (user_id,))
    user = cur.fetchone()
    cur.execute("SELECT * FROM Goals WHERE UserID=%s ORDER BY GoalID DESC LIMIT 1", (user_id,))
    goal = cur.fetchone() or {"DailyCalories":2000,"ProteinGoal":100,"CarbsGoal":250,"FatGoal":65,"TargetWeight":70}
    cur.execute("""SELECT COALESCE(SUM(f.Calories * mi.Quantity),0) Calories,
                          COALESCE(SUM(n.Protein * mi.Quantity),0) Protein,
                          COALESCE(SUM(n.Carbohydrates * mi.Quantity),0) Carbs,
                          COALESCE(SUM(n.Fat * mi.Quantity),0) Fat
                   FROM Meals m
                   JOIN MealItems mi ON m.MealID=mi.MealID
                   JOIN Foods f ON mi.FoodID=f.FoodID
                   JOIN Nutrition n ON f.FoodID=n.FoodID
                   WHERE m.UserID=%s AND m.MealDate=CURDATE()""", (user_id,))
    totals = cur.fetchone()
    cur.execute("""SELECT m.MealType, f.FoodName, mi.Quantity,
                          f.Calories*mi.Quantity Calories
                   FROM Meals m JOIN MealItems mi ON m.MealID=mi.MealID
                   JOIN Foods f ON mi.FoodID=f.FoodID
                   WHERE m.UserID=%s AND m.MealDate=CURDATE()
                   ORDER BY m.MealID DESC""", (user_id,))
    meals = cur.fetchall()
    cur.execute("""SELECT COALESCE(SUM(CaloriesBurned),0) Burned
                   FROM Exercise WHERE UserID=%s AND ExerciseDate=CURDATE()""", (user_id,))
    burned = cur.fetchone()["Burned"]
    cur.close(); db.close()
    return user, goal, totals, meals, burned

@app.route("/dashboard")
def dashboard():
    if not logged_in(): return redirect(url_for("login"))
    data = dashboard_data(session["user_id"])
    return render_template("dashboard.html", user=data[0], goal=data[1], totals=data[2],
                           meals=data[3], burned=data[4])

@app.route("/foods", methods=["GET","POST"])
def foods():
    if not logged_in(): return redirect(url_for("login"))
    db=get_db(); cur=db.cursor(dictionary=True)
    if request.method=="POST":
        name=request.form["food_name"]; serving=request.form["serving_size"]
        calories=float(request.form["calories"])
        protein=float(request.form.get("protein",0)); carbs=float(request.form.get("carbs",0)); fat=float(request.form.get("fat",0))
        cur.execute("INSERT INTO Foods(FoodName,ServingSize,Calories) VALUES(%s,%s,%s)",(name,serving,calories))
        food_id=cur.lastrowid
        cur.execute("INSERT INTO Nutrition(FoodID,Protein,Carbohydrates,Fat) VALUES(%s,%s,%s,%s)",(food_id,protein,carbs,fat))
        db.commit(); flash("Food added.")
    cur.execute("""SELECT f.*, n.Protein,n.Carbohydrates,n.Fat FROM Foods f
                   JOIN Nutrition n ON f.FoodID=n.FoodID ORDER BY f.FoodName""")
    rows=cur.fetchall(); cur.close(); db.close()
    return render_template("foods.html", foods=rows)

@app.route("/meals", methods=["GET","POST"])
def meals():
    if not logged_in(): return redirect(url_for("login"))
    db=get_db(); cur=db.cursor(dictionary=True)
    if request.method=="POST":
        meal_type=request.form["meal_type"]; food_id=int(request.form["food_id"]); qty=float(request.form["quantity"])
        cur.execute("SELECT MealID FROM Meals WHERE UserID=%s AND MealType=%s AND MealDate=CURDATE()", (session["user_id"],meal_type))
        meal=cur.fetchone()
        if meal: meal_id=meal["MealID"]
        else:
            cur.execute("INSERT INTO Meals(UserID,MealType,MealDate) VALUES(%s,%s,CURDATE())",(session["user_id"],meal_type))
            meal_id=cur.lastrowid
        cur.execute("INSERT INTO MealItems(MealID,FoodID,Quantity) VALUES(%s,%s,%s)",(meal_id,food_id,qty))
        db.commit(); flash("Meal item added.")
        return redirect(url_for("meals"))
    cur.execute("SELECT FoodID,FoodName,ServingSize FROM Foods ORDER BY FoodName")
    foods_list=cur.fetchall()
    cur.execute("""SELECT mi.MealItemID,m.MealType,f.FoodName,mi.Quantity,
                          f.Calories*mi.Quantity Calories
                   FROM MealItems mi JOIN Meals m ON mi.MealID=m.MealID
                   JOIN Foods f ON mi.FoodID=f.FoodID
                   WHERE m.UserID=%s AND m.MealDate=CURDATE()
                   ORDER BY m.MealID DESC""",(session["user_id"],))
    items=cur.fetchall(); cur.close(); db.close()
    return render_template("meals.html", foods=foods_list, items=items)

@app.route("/meal/delete/<int:item_id>")
def delete_meal(item_id):
    if not logged_in(): return redirect(url_for("login"))
    db=get_db(); cur=db.cursor()
    cur.execute("""DELETE mi FROM MealItems mi JOIN Meals m ON mi.MealID=m.MealID
                   WHERE mi.MealItemID=%s AND m.UserID=%s""",(item_id,session["user_id"]))
    db.commit(); cur.close(); db.close()
    return redirect(url_for("meals"))

@app.route("/goals", methods=["GET","POST"])
def goals():
    if not logged_in(): return redirect(url_for("login"))
    db=get_db(); cur=db.cursor(dictionary=True)
    if request.method=="POST":
        vals=(session["user_id"],request.form["daily"],request.form["protein"],request.form["carbs"],request.form["fat"],request.form["target"])
        cur.execute("""INSERT INTO Goals(UserID,DailyCalories,ProteinGoal,CarbsGoal,FatGoal,TargetWeight)
                       VALUES(%s,%s,%s,%s,%s,%s)""",vals)
        db.commit()
        return redirect(url_for("goals"))
    cur.execute("SELECT * FROM Goals WHERE UserID=%s ORDER BY GoalID DESC LIMIT 1",(session["user_id"],))
    goal=cur.fetchone(); cur.close(); db.close()
    return render_template("goals.html", goal=goal)

@app.route("/weight", methods=["GET","POST"])
def weight():
    if not logged_in(): return redirect(url_for("login"))
    db=get_db(); cur=db.cursor(dictionary=True)
    if request.method=="POST":
        cur.execute("INSERT INTO WeightHistory(UserID,Weight,RecordDate) VALUES(%s,%s,%s)",
                    (session["user_id"],request.form["weight"],request.form["date"]))
        cur.execute("UPDATE Users SET CurrentWeight=%s WHERE UserID=%s",(request.form["weight"],session["user_id"]))
        db.commit()
    cur.execute("SELECT * FROM WeightHistory WHERE UserID=%s ORDER BY RecordDate DESC",(session["user_id"],))
    history=cur.fetchall(); cur.close(); db.close()
    return render_template("weight.html", history=history)

@app.route("/exercise", methods=["GET","POST"])
def exercise():
    if not logged_in(): return redirect(url_for("login"))
    db=get_db(); cur=db.cursor(dictionary=True)
    if request.method=="POST":
        cur.execute("""INSERT INTO Exercise(UserID,ExerciseName,Duration,CaloriesBurned,ExerciseDate)
                       VALUES(%s,%s,%s,%s,%s)""",
                    (session["user_id"],request.form["name"],request.form["duration"],request.form["burned"],request.form["date"]))
        db.commit()
    cur.execute("SELECT * FROM Exercise WHERE UserID=%s ORDER BY ExerciseDate DESC",(session["user_id"],))
    rows=cur.fetchall(); cur.close(); db.close()
    return render_template("exercise.html", exercises=rows)

@app.route("/reports")
def reports():
    if not logged_in(): return redirect(url_for("login"))
    db=get_db(); cur=db.cursor(dictionary=True)
    cur.execute("""SELECT m.MealDate date,
                   COALESCE(SUM(f.Calories*mi.Quantity),0) calories,
                   COALESCE(SUM(n.Protein*mi.Quantity),0) protein,
                   COALESCE(SUM(n.Carbohydrates*mi.Quantity),0) carbs,
                   COALESCE(SUM(n.Fat*mi.Quantity),0) fat
                   FROM Meals m JOIN MealItems mi ON m.MealID=mi.MealID
                   JOIN Foods f ON mi.FoodID=f.FoodID JOIN Nutrition n ON f.FoodID=n.FoodID
                   WHERE m.UserID=%s GROUP BY m.MealDate ORDER BY m.MealDate DESC LIMIT 7""",(session["user_id"],))
    report=cur.fetchall()
    cur.execute("SELECT RecordDate date,Weight weight FROM WeightHistory WHERE UserID=%s ORDER BY RecordDate",(session["user_id"],))
    weights=cur.fetchall(); cur.close(); db.close()
    return render_template("reports.html", report=report, weights=weights)

if __name__ == "__main__":
    app.run(debug=True)
