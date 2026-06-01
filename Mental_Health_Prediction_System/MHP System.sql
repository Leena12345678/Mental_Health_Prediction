CREATE DATABASE IF NOT EXISTS mental_health;
USE mental_health;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100),
  age INT,
  gender VARCHAR(10),
  email VARCHAR(100) UNIQUE,
  password VARCHAR(100)
);

show tables;