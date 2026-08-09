CREATE DATABASE IF NOT EXISTS macrofit;
USE macrofit;

CREATE TABLE Users (
    UserID INT PRIMARY KEY AUTO_INCREMENT,
    Name VARCHAR(100) NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Password VARCHAR(255) NOT NULL,
    Age INT,
    Gender VARCHAR(20),
    Height DECIMAL(5,2),
    CurrentWeight DECIMAL(5,2),
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Foods (
    FoodID INT PRIMARY KEY AUTO_INCREMENT,
    FoodName VARCHAR(100) NOT NULL,
    ServingSize VARCHAR(50),
    Calories DECIMAL(8,2) NOT NULL
);

CREATE TABLE Nutrition (
    NutritionID INT PRIMARY KEY AUTO_INCREMENT,
    FoodID INT NOT NULL UNIQUE,
    Protein DECIMAL(8,2) DEFAULT 0,
    Carbohydrates DECIMAL(8,2) DEFAULT 0,
    Fat DECIMAL(8,2) DEFAULT 0,
    FOREIGN KEY (FoodID) REFERENCES Foods(FoodID) ON DELETE CASCADE
);

CREATE TABLE Meals (
    MealID INT PRIMARY KEY AUTO_INCREMENT,
    UserID INT NOT NULL,
    MealType VARCHAR(30) NOT NULL,
    MealDate DATE NOT NULL,
    FOREIGN KEY (UserID) REFERENCES Users(UserID) ON DELETE CASCADE
);

CREATE TABLE MealItems (
    MealItemID INT PRIMARY KEY AUTO_INCREMENT,
    MealID INT NOT NULL,
    FoodID INT NOT NULL,
    Quantity DECIMAL(8,2) NOT NULL CHECK (Quantity > 0),
    FOREIGN KEY (MealID) REFERENCES Meals(MealID) ON DELETE CASCADE,
    FOREIGN KEY (FoodID) REFERENCES Foods(FoodID)
);

CREATE TABLE Goals (
    GoalID INT PRIMARY KEY AUTO_INCREMENT,
    UserID INT NOT NULL,
    DailyCalories DECIMAL(8,2),
    ProteinGoal DECIMAL(8,2),
    CarbsGoal DECIMAL(8,2),
    FatGoal DECIMAL(8,2),
    TargetWeight DECIMAL(5,2),
    FOREIGN KEY (UserID) REFERENCES Users(UserID) ON DELETE CASCADE
);

CREATE TABLE WeightHistory (
    WeightID INT PRIMARY KEY AUTO_INCREMENT,
    UserID INT NOT NULL,
    Weight DECIMAL(5,2) NOT NULL CHECK (Weight > 0),
    RecordDate DATE NOT NULL,
    FOREIGN KEY (UserID) REFERENCES Users(UserID) ON DELETE CASCADE
);

CREATE TABLE Exercise (
    ExerciseID INT PRIMARY KEY AUTO_INCREMENT,
    UserID INT NOT NULL,
    ExerciseName VARCHAR(100) NOT NULL,
    Duration INT CHECK (Duration >= 0),
    CaloriesBurned DECIMAL(8,2) DEFAULT 0 CHECK (CaloriesBurned >= 0),
    ExerciseDate DATE NOT NULL,
    FOREIGN KEY (UserID) REFERENCES Users(UserID) ON DELETE CASCADE
);

CREATE TABLE DailySummary (
    SummaryID INT PRIMARY KEY AUTO_INCREMENT,
    UserID INT NOT NULL,
    SummaryDate DATE NOT NULL,
    TotalCalories DECIMAL(8,2) DEFAULT 0,
    TotalProtein DECIMAL(8,2) DEFAULT 0,
    TotalCarbs DECIMAL(8,2) DEFAULT 0,
    TotalFat DECIMAL(8,2) DEFAULT 0,
    CaloriesBurned DECIMAL(8,2) DEFAULT 0,
    UNIQUE(UserID, SummaryDate),
    FOREIGN KEY (UserID) REFERENCES Users(UserID) ON DELETE CASCADE
);

CREATE VIEW MealDetailsView AS
SELECT m.UserID,m.MealID,m.MealType,m.MealDate,
       f.FoodName,mi.Quantity,
       f.Calories*mi.Quantity AS Calories,
       n.Protein*mi.Quantity AS Protein,
       n.Carbohydrates*mi.Quantity AS Carbs,
       n.Fat*mi.Quantity AS Fat
FROM Meals m
JOIN MealItems mi ON m.MealID=mi.MealID
JOIN Foods f ON mi.FoodID=f.FoodID
JOIN Nutrition n ON f.FoodID=n.FoodID;

CREATE VIEW WeightProgressView AS
SELECT u.UserID,u.Name,w.RecordDate,w.Weight,g.TargetWeight
FROM Users u
JOIN WeightHistory w ON u.UserID=w.UserID
LEFT JOIN Goals g ON u.UserID=g.UserID;

DELIMITER //

CREATE PROCEDURE GetUserDailySummary(IN p_UserID INT, IN p_Date DATE)
BEGIN
    SELECT p_UserID AS UserID, p_Date AS SummaryDate,
           COALESCE(SUM(f.Calories*mi.Quantity),0) AS TotalCalories,
           COALESCE(SUM(n.Protein*mi.Quantity),0) AS TotalProtein,
           COALESCE(SUM(n.Carbohydrates*mi.Quantity),0) AS TotalCarbs,
           COALESCE(SUM(n.Fat*mi.Quantity),0) AS TotalFat
    FROM Meals m
    JOIN MealItems mi ON m.MealID=mi.MealID
    JOIN Foods f ON mi.FoodID=f.FoodID
    JOIN Nutrition n ON f.FoodID=n.FoodID
    WHERE m.UserID=p_UserID AND m.MealDate=p_Date;
END//

CREATE PROCEDURE GetUserWeightHistory(IN p_UserID INT)
BEGIN
    SELECT RecordDate,Weight
    FROM WeightHistory
    WHERE UserID=p_UserID
    ORDER BY RecordDate;
END//

CREATE TRIGGER after_meal_item_insert
AFTER INSERT ON MealItems
FOR EACH ROW
BEGIN
    DECLARE v_user INT;
    DECLARE v_date DATE;
    SELECT UserID,MealDate INTO v_user,v_date
    FROM Meals WHERE MealID=NEW.MealID;
    INSERT INTO DailySummary(UserID,SummaryDate)
    VALUES(v_user,v_date)
    ON DUPLICATE KEY UPDATE SummaryID=SummaryID;
END//

CREATE TRIGGER after_meal_item_delete
AFTER DELETE ON MealItems
FOR EACH ROW
BEGIN
    DECLARE v_user INT;
    DECLARE v_date DATE;
    SELECT UserID,MealDate INTO v_user,v_date
    FROM Meals WHERE MealID=OLD.MealID;
    INSERT INTO DailySummary(UserID,SummaryDate)
    VALUES(v_user,v_date)
    ON DUPLICATE KEY UPDATE SummaryID=SummaryID;
END//

DELIMITER ;

INSERT INTO Foods(FoodName,ServingSize,Calories) VALUES
('Rice','1 cup',205),('Chicken Breast','100 g',165),('Egg','1 large',78),
('Banana','1 medium',105),('Apple','1 medium',95),('Milk','1 cup',122),
('Bread','1 slice',79),('Fish','100 g',206),('Potato','100 g',87),
('Mixed Vegetables','1 cup',80);

INSERT INTO Nutrition(FoodID,Protein,Carbohydrates,Fat) VALUES
(1,4.3,44.5,0.4),(2,31,0,3.6),(3,6.3,0.6,5.3),(4,1.3,27,0.4),
(5,0.5,25,0.3),(6,8,12,5),(7,2.7,13,1),(8,22,0,12),
(9,1.9,20,0.1),(10,3,16,0.5);
