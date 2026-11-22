-- ============================================================================
-- File: schema.sql
-- Owner: All Group Members
-- Purpose: Creates the pokenav_db database and all 6 relational tables &
--          populates each table with at least 10 records each.
-- ============================================================================

DROP DATABASE IF EXISTS pokenav_db;
CREATE DATABASE pokenav_db;
USE pokenav_db;

-- ---------------------------------------------------------------------------
-- Tables (parents first, children after)
-- ---------------------------------------------------------------------------

CREATE TABLE location (
  location_code VARCHAR(10) PRIMARY KEY,
  location_name VARCHAR(50) NOT NULL,
  location_type VARCHAR(20),
  region        VARCHAR(20)
);

CREATE TABLE pokemon (
  pokedex_num    INT PRIMARY KEY,
  pokemon_name   VARCHAR(30) NOT NULL,
  primary_type   VARCHAR(20),
  secondary_type VARCHAR(20),
  class          VARCHAR(20),
  height_m       DECIMAL(4,2),
  weight_kg      DECIMAL(6,2),
  description    TEXT
);

CREATE TABLE users (
  user_id           INT PRIMARY KEY AUTO_INCREMENT,
  last_name         VARCHAR(30),
  first_name        VARCHAR(30),
  hometown          VARCHAR(50),
  registration_date DATE
);

CREATE TABLE pokemon_location (
  encounter_code   INT PRIMARY KEY AUTO_INCREMENT,
  pokedex_num      INT,
  location_code    VARCHAR(10),
  encounter_method VARCHAR(30),
  time_of_day      VARCHAR(10),
  spawn_rate       DECIMAL(5,2),
  min_level        INT,
  max_level        INT,
  FOREIGN KEY (pokedex_num)   REFERENCES pokemon(pokedex_num),
  FOREIGN KEY (location_code) REFERENCES location(location_code)
);

CREATE TABLE user_target (
  user_id       INT,
  pokedex_num   INT,
  date_targeted DATE,
  PRIMARY KEY (user_id, pokedex_num),
  FOREIGN KEY (user_id)     REFERENCES users(user_id),
  FOREIGN KEY (pokedex_num) REFERENCES pokemon(pokedex_num)
);

CREATE TABLE user_caught (
  user_id     INT,
  pokedex_num INT,
  date_caught DATE,
  PRIMARY KEY (user_id, pokedex_num),
  FOREIGN KEY (user_id)     REFERENCES users(user_id),
  FOREIGN KEY (pokedex_num) REFERENCES pokemon(pokedex_num)
);

-- ---------------------------------------------------------------------------
-- Data: pokemon (#1-55). class and description are NULL for now.
-- ---------------------------------------------------------------------------

INSERT INTO pokemon (pokedex_num, pokemon_name, primary_type, secondary_type, class, height_m, weight_kg, description) VALUES
(1,  'Bulbasaur',  'Grass',    'Poison',  NULL, 0.7,  6.9,   NULL),
(2,  'Ivysaur',    'Grass',    'Poison',  NULL, 1.0,  13.0,  NULL),
(3,  'Venusaur',   'Grass',    'Poison',  NULL, 2.0,  100.0, NULL),
(4,  'Charmander', 'Fire',     NULL,      NULL, 0.6,  8.5,   NULL),
(5,  'Charmeleon', 'Fire',     NULL,      NULL, 1.1,  19.0,  NULL),
(6,  'Charizard',  'Fire',     'Flying',  NULL, 1.7,  90.5,  NULL),
(7,  'Squirtle',   'Water',    NULL,      NULL, 0.5,  9.0,   NULL),
(8,  'Wartortle',  'Water',    NULL,      NULL, 1.0,  22.5,  NULL),
(9,  'Blastoise',  'Water',    NULL,      NULL, 1.6,  85.5,  NULL),
(10, 'Caterpie',   'Bug',      NULL,      NULL, 0.3,  2.9,   NULL),
(11, 'Metapod',    'Bug',      NULL,      NULL, 0.7,  9.9,   NULL),
(12, 'Butterfree', 'Bug',      'Flying',  NULL, 1.1,  32.0,  NULL),
(13, 'Weedle',     'Bug',      'Poison',  NULL, 0.3,  3.2,   NULL),
(14, 'Kakuna',     'Bug',      'Poison',  NULL, 0.6,  10.0,  NULL),
(15, 'Beedrill',   'Bug',      'Poison',  NULL, 1.0,  29.5,  NULL),
(16, 'Pidgey',     'Normal',   'Flying',  NULL, 0.3,  1.8,   NULL),
(17, 'Pidgeotto',  'Normal',   'Flying',  NULL, 1.1,  30.0,  NULL),
(18, 'Pidgeot',    'Normal',   'Flying',  NULL, 1.5,  39.5,  NULL),
(19, 'Rattata',    'Normal',   NULL,      NULL, 0.3,  3.5,   NULL),
(20, 'Raticate',   'Normal',   NULL,      NULL, 0.7,  18.5,  NULL),
(21, 'Spearow',    'Normal',   'Flying',  NULL, 0.3,  2.0,   NULL),
(22, 'Fearow',     'Normal',   'Flying',  NULL, 1.2,  38.0,  NULL),
(23, 'Ekans',      'Poison',   NULL,      NULL, 2.0,  6.9,   NULL),
(24, 'Arbok',      'Poison',   NULL,      NULL, 3.5,  65.0,  NULL),
(25, 'Pikachu',    'Electric', NULL,      NULL, 0.4,  6.0,   NULL),
(26, 'Raichu',     'Electric', NULL,      NULL, 0.8,  30.0,  NULL),
(27, 'Sandshrew',  'Ground',   NULL,      NULL, 0.6,  12.0,  NULL),
(28, 'Sandslash',  'Ground',   NULL,      NULL, 1.0,  29.5,  NULL),
(29, 'Nidoran F',  'Poison',   NULL,      NULL, 0.4,  7.0,   NULL),
(30, 'Nidorina',   'Poison',   NULL,      NULL, 0.8,  20.0,  NULL),
(31, 'Nidoqueen',  'Poison',   'Ground',  NULL, 1.3,  60.0,  NULL),
(32, 'Nidoran M',  'Poison',   NULL,      NULL, 0.5,  9.0,   NULL),
(33, 'Nidorino',   'Poison',   NULL,      NULL, 0.9,  19.5,  NULL),
(34, 'Nidoking',   'Poison',   'Ground',  NULL, 1.4,  62.0,  NULL),
(35, 'Clefairy',   'Fairy',    NULL,      NULL, 0.6,  7.5,   NULL),
(36, 'Clefable',   'Fairy',    NULL,      NULL, 1.3,  40.0,  NULL),
(37, 'Vulpix',     'Fire',     NULL,      NULL, 0.6,  9.9,   NULL),
(38, 'Ninetales',  'Fire',     NULL,      NULL, 1.1,  19.9,  NULL),
(39, 'Jigglypuff', 'Normal',   'Fairy',   NULL, 0.5,  5.5,   NULL),
(40, 'Wigglytuff', 'Normal',   'Fairy',   NULL, 1.0,  12.0,  NULL),
(41, 'Zubat',      'Poison',   'Flying',  NULL, 0.8,  7.5,   NULL),
(42, 'Golbat',     'Poison',   'Flying',  NULL, 1.6,  55.0,  NULL),
(43, 'Oddish',     'Grass',    'Poison',  NULL, 0.5,  5.4,   NULL),
(44, 'Gloom',      'Grass',    'Poison',  NULL, 0.8,  8.6,   NULL),
(45, 'Vileplume',  'Grass',    'Poison',  NULL, 1.2,  18.6,  NULL),
(46, 'Paras',      'Bug',      'Grass',   NULL, 0.3,  5.4,   NULL),
(47, 'Parasect',   'Bug',      'Grass',   NULL, 1.0,  29.5,  NULL),
(48, 'Venonat',    'Bug',      'Poison',  NULL, 1.0,  30.0,  NULL),
(49, 'Venomoth',   'Bug',      'Poison',  NULL, 1.5,  12.5,  NULL),
(50, 'Diglett',    'Ground',   NULL,      NULL, 0.2,  0.8,   NULL),
(51, 'Dugtrio',    'Ground',   NULL,      NULL, 0.7,  33.3,  NULL),
(52, 'Meowth',     'Normal',   NULL,      NULL, 0.4,  4.2,   NULL),
(53, 'Persian',    'Normal',   NULL,      NULL, 1.0,  32.0,  NULL),
(54, 'Psyduck',    'Water',    NULL,      NULL, 0.8,  19.6,  NULL),
(55, 'Golduck',    'Water',    NULL,      NULL, 1.7,  76.6,  NULL);

-- ---------------------------------------------------------------------------
-- TODO: add at least 10 records each for location, users, pokemon_location,
--       user_target, and user_caught (in that order, because of the foreign keys).
-- ---------------------------------------------------------------------------
