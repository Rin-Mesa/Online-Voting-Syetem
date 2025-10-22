-- MySQL schema for Online Voting System (XAMPP)
-- Run this in phpMyAdmin (XAMPP) or mysql client.

CREATE DATABASE IF NOT EXISTS online_voting CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE online_voting;

-- Users table
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(255) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL,
  is_admin TINYINT DEFAULT 0,
  has_voted TINYINT DEFAULT 0
) ENGINE=InnoDB;

-- Candidates table
CREATE TABLE IF NOT EXISTS candidates (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(255) NOT NULL UNIQUE,
  votes INT DEFAULT 0
) ENGINE=InnoDB;

-- Vote history table
CREATE TABLE IF NOT EXISTS vote_history (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  candidate_id INT NOT NULL,
  ip_address VARCHAR(45),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_vh_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_vh_candidate FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Registration history table
CREATE TABLE IF NOT EXISTS registration_history (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  email VARCHAR(255) NOT NULL,
  ip_address VARCHAR(45),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_rh_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Seed data
INSERT IGNORE INTO users (email, password, is_admin, has_voted)
VALUES ('admin@example.com', '$pbkdf2-sha256$29000$placeholder$hash', 1, 0);
-- Note: Replace the password hash above with one generated in your app, or just log in using SQLite and change later.

INSERT IGNORE INTO candidates (name) VALUES ('John Doe');
INSERT IGNORE INTO candidates (name) VALUES ('Jane Smith');
INSERT IGNORE INTO candidates (name) VALUES ('Bob Johnson');
