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
  time_of_day      VARCHAR(20),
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
-- Data: locations (12 records - just the towns & cities + route 1 so far)
-- ---------------------------------------------------------------------------

INSERT INTO location (location_code, location_name, location_type, region) VALUES
-- Kanto: 
('LOC001', 'Pallet Town',     'Town',   'Kanto'),
('LOC002', 'Viridian City',   'City',   'Kanto'),
('LOC003', 'Pewter City',     'City',   'Kanto'),
('LOC004', 'Cerulean City',   'City',   'Kanto'),
('LOC005', 'Lavender Town',   'Town',   'Kanto'),
('LOC006', 'Vermilion City',  'City',   'Kanto'),
('LOC007', 'Celadon City',    'City',   'Kanto'),
('LOC008', 'Fuchsia City',    'City',   'Kanto'),
('LOC009', 'Cinnabar Island', 'Island', 'Kanto'),
('LOC010', 'Indigo Plateau',  'League', 'Kanto'),
('LOC011', 'Saffron City',    'City',   'Kanto'),
('LOC012', 'Route 1',         'Route',  'Kanto'),
('LOC013', 'Route 2',         'Route',  'Kanto'),
('LOC014', 'Route 3',         'Route',  'Kanto'),
('LOC015', 'Route 4',         'Route',  'Kanto'),
('LOC016', 'Route 22',        'Route',  'Kanto'),
('LOC017', 'Route 24',        'Route',  'Kanto'),
('LOC018', 'Viridian Forest', 'Forest', 'Kanto'),
('LOC019', 'Mt. Moon',        'Cave',   'Kanto'),
('LOC020', 'Rock Tunnel',     'Cave',   'Kanto'),
-- Johto
('LOC021', 'New Bark Town',   'Town',   'Johto'),
('LOC022', 'Violet City',     'City',   'Johto'),
('LOC023', 'Route 29',        'Route',  'Johto'),
('LOC024', 'Route 30',        'Route',  'Johto'),
('LOC025', 'Route 31',        'Route',  'Johto'),
('LOC026', 'Route 32',        'Route',  'Johto'),
('LOC027', 'Ilex Forest',     'Forest', 'Johto'),
('LOC028', 'Union Cave',      'Cave',   'Johto'),
('LOC029', 'Dark Cave',       'Cave',   'Johto'),
('LOC030', 'Ruins of Alph',   'Ruins',  'Johto'),
('LOC031', 'National Park',   'Park',   'Johto'),
('LOC032', 'Lake of Rage',    'Lake',   'Johto');

-- ---------------------------------------------------------------------------
-- Data: pokemon (#1-#251)
-- ---------------------------------------------------------------------------

INSERT INTO pokemon (pokedex_num, pokemon_name, primary_type, secondary_type, class, height_m, weight_kg, description) VALUES
(1,  'Bulbasaur',  'Grass',    'Poison',  'Starter', 0.7,  6.9,   'A strange seed was planted on its back at birth. The plant sprouts and grows with this POKéMON.'),
(2,  'Ivysaur',    'Grass',    'Poison',  'Starter', 1.0,  13.0,  'When the bulb on its back grows large, it appears to lose the ability to stand on its hind legs.'),
(3,  'Venusaur',   'Grass',    'Poison',  'Starter', 2.0,  100.0, 'The plant blooms when it is absorbing solar energy. It stays on the move to seek sunlight.'),
(4,  'Charmander', 'Fire',     NULL,      'Starter', 0.6,  8.5,   'Obviously prefers hot places. When it rains, steam is said to spout from the tip of its tail.'),
(5,  'Charmeleon', 'Fire',     NULL,      'Starter', 1.1,  19.0,  'When it swings its burning tail, it elevates the temperature to unbearably high levels.'),
(6,  'Charizard',  'Fire',     'Flying',  'Starter', 1.7,  90.5,  'Spits fire that is hot enough to melt boulders. Known to cause forest fires unintentionally.'),
(7,  'Squirtle',   'Water',    NULL,      'Starter', 0.5,  9.0,   'After birth, its back swells and hardens into a shell. Powerfully sprays foam from its mouth.'),
(8,  'Wartortle',  'Water',    NULL,      'Starter', 1.0,  22.5,  'Often hides in water to stalk unwary prey. For swimming fast, it moves its ears to maintain balance.'),
(9,  'Blastoise',  'Water',    NULL,      'Starter', 1.6,  85.5,  'A brutal POKéMON with pressurized water jets on its shell. They are used for high speed tackles.'),
(10, 'Caterpie',   'Bug',      NULL,      'Regular', 0.3,  2.9,   'Its short feet are tipped with suction pads that enable it to tirelessly climb slopes and walls.'),
(11, 'Metapod',    'Bug',      NULL,      'Regular', 0.7,  9.9,   'This POKéMON is vulnerable to attack while its shell is soft, exposing its weak and tender body.'),
(12, 'Butterfree', 'Bug',      'Flying',  'Regular', 1.1,  32.0,  'In battle, it flaps its wings at high speed to release highly toxic dust into the air.'),
(13, 'Weedle',     'Bug',      'Poison',  'Regular', 0.3,  3.2,   'Often found in forests, eating leaves. It has a sharp venomous stinger on its head.'),
(14, 'Kakuna',     'Bug',      'Poison',  'Regular', 0.6,  10.0,  'Almost incapable of moving, this POKéMON can only harden its shell to protect itself from predators.'),
(15, 'Beedrill',   'Bug',      'Poison',  'Regular', 1.0,  29.5,  'Flies at high speed and attacks using its large venomous stingers on its forelegs and tail.'),
(16, 'Pidgey',     'Normal',   'Flying',  'Regular', 0.3,  1.8,   'A common sight in forests and woods. It flaps its wings at ground level to kick up blinding sand.'),
(17, 'Pidgeotto',  'Normal',   'Flying',  'Regular', 1.1,  30.0,  'Very protective of its sprawling territorial area, this POKéMON will fiercely peck at any intruder.'),
(18, 'Pidgeot',    'Normal',   'Flying',  'Regular', 1.5,  39.5,  'When hunting, it skims the surface of water at high speed to pick off unwary prey such as MAGIKARP.'),
(19, 'Rattata',    'Normal',   NULL,      'Regular', 0.3,  3.5,   'Bites anything when it attacks. Small and very quick, it is a common sight in many places.'),
(20, 'Raticate',   'Normal',   NULL,      'Regular', 0.7,  18.5,  'It uses its whiskers to maintain its balance. It apparently slows down if they are cut off.'),
(21, 'Spearow',    'Normal',   'Flying',  'Regular', 0.3,  2.0,   'Eats bugs in grassy areas. It has to flap its short wings at high speed to stay airborne.'),
(22, 'Fearow',     'Normal',   'Flying',  'Regular', 1.2,  38.0,  'With its huge and magnificent wings, it can keep aloft without ever having to land for rest.'),
(23, 'Ekans',      'Poison',   NULL,      'Regular', 2.0,  6.9,   'Moves silently and stealthily. Eats the eggs of birds, such as PIDGEY and SPEAROW, whole.'),
(24, 'Arbok',      'Poison',   NULL,      'Regular', 3.5,  65.0,  'It is rumored that the ferocious warning markings on its belly differ from area to area.'),
(25, 'Pikachu',    'Electric', NULL,      'Regular', 0.4,  6.0,   'When several of these POKéMON gather, their electricity could build and cause lightning storms.'),
(26, 'Raichu',     'Electric', NULL,      'Regular', 0.8,  30.0,  'Its long tail serves as a ground to protect itself from its own high voltage power.'),
(27, 'Sandshrew',  'Ground',   NULL,      'Regular', 0.6,  12.0,  'Burrows deep underground in arid locations far from water. It only emerges to hunt for food.'),
(28, 'Sandslash',  'Ground',   NULL,      'Regular', 1.0,  29.5,  'Curls up into a spiny ball when threatened. It can roll while curled up to attack or escape.'),
(29, 'Nidoran F',  'Poison',   NULL,      'Regular', 0.4,  7.0,   'Although small, its venomous barbs render this POKéMON dangerous. The female has smaller horns.'),
(30, 'Nidorina',   'Poison',   NULL,      'Regular', 0.8,  20.0,  'The female''s horn develops slowly. Prefers physical attacks such as clawing and biting.'),
(31, 'Nidoqueen',  'Poison',   'Ground',  'Regular', 1.3,  60.0,  'Its hard scales provide strong protection. It uses its hefty bulk to execute powerful moves.'),
(32, 'Nidoran M',  'Poison',   NULL,      'Regular', 0.5,  9.0,   'Stiffens its ears to sense danger. The larger its horns, the more powerful its secreted venom.'),
(33, 'Nidorino',   'Poison',   NULL,      'Regular', 0.9,  19.5,  'An aggressive POKéMON that is quick to attack. The horn on its head secretes a powerful venom.'),
(34, 'Nidoking',   'Poison',   'Ground',  'Regular', 1.4,  62.0,  'It uses its powerful tail in battle to smash, constrict, then break the prey''s bones.'),
(35, 'Clefairy',   'Fairy',    NULL,      'Regular', 0.6,  7.5,   'Its magical and cute appeal has many admirers. It is rare and found only in certain areas.'),
(36, 'Clefable',   'Fairy',    NULL,      'Regular', 1.3,  40.0,  'A timid fairy POKéMON that is rarely seen. It will run and hide the moment it senses people.'),
(37, 'Vulpix',     'Fire',     NULL,      'Regular', 0.6,  9.9,   'At the time of birth, it has just one tail. The tail splits from its tip as it grows older.'),
(38, 'Ninetales',  'Fire',     NULL,      'Regular', 1.1,  19.9,  'Very smart and very vengeful. Grabbing one of its many tails could result in a 1000-year curse.'),
(39, 'Jigglypuff', 'Normal',   'Fairy',   'Regular', 0.5,  5.5,   'When its huge eyes light up, it sings a mysteriously soothing melody that lulls its enemies to sleep.'),
(40, 'Wigglytuff', 'Normal',   'Fairy',   'Regular', 1.0,  12.0,  'The body is soft and rubbery. When angered, it will suck in air and inflate itself to an enormous size.'),
(41, 'Zubat',      'Poison',   'Flying',  'Regular', 0.8,  7.5,   'Forms colonies in perpetually dark places. Uses ultrasonic waves to identify and approach targets.'),
(42, 'Golbat',     'Poison',   'Flying',  'Regular', 1.6,  55.0,  'Once it strikes, it will not stop draining energy from the victim even if it gets too heavy to fly.'),
(43, 'Oddish',     'Grass',    'Poison',  'Regular', 0.5,  5.4,   'During the day, it keeps its face buried in the ground. At night, it wanders around sowing its seeds.'),
(44, 'Gloom',      'Grass',    'Poison',  'Regular', 0.8,  8.6,   'The fluid that oozes from its mouth isn''t drool. It is a nectar that is used to attract prey.'),
(45, 'Vileplume',  'Grass',    'Poison',  'Regular', 1.2,  18.6,  'The larger its petals, the more toxic pollen it contains. Its big head is heavy and hard to hold up.'),
(46, 'Paras',      'Bug',      'Grass',   'Regular', 0.3,  5.4,   'Burrows to suck tree roots. The mushrooms on its back grow by drawing nutrients from the bug host.'),
(47, 'Parasect',   'Bug',      'Grass',   'Regular', 1.0,  29.5,  'A host-parasite pair in which the parasite mushroom has taken over the host bug. Prefers damp places.'),
(48, 'Venonat',    'Bug',      'Poison',  'Regular', 1.0,  30.0,  'Lives in the shadows of tall trees where it eats insects. It is attracted by light at night.'),
(49, 'Venomoth',   'Bug',      'Poison',  'Regular', 1.5,  12.5,  'The dust-like scales covering its wings are color coded to indicate the kinds of poison it has.'),
(50, 'Diglett',    'Ground',   NULL,      'Regular', 0.2,  0.8,   'Lives about one yard underground where it feeds on plant roots. It sometimes appears above ground.'),
(51, 'Dugtrio',    'Ground',   NULL,      'Regular', 0.7,  33.3,  'A team of DIGLETT triplets. It triggers huge earthquakes by burrowing 60 miles underground.'),
(52, 'Meowth',     'Normal',   NULL,      'Regular', 0.4,  4.2,   'Adores circular objects. Wanders the streets on a nightly basis to look for dropped loose change.'),
(53, 'Persian',    'Normal',   NULL,      'Regular', 1.0,  32.0,  'Although its fur has many admirers, it is tough to raise as a pet because of its fickle meanness.'),
(54, 'Psyduck',    'Water',    NULL,      'Regular', 0.8,  19.6,  'While lulling its enemies with its vacant look, this wily POKéMON will use psychokinetic powers.'),
(55, 'Golduck',    'Water',    NULL,      'Regular', 1.7,  76.6,  'Often seen swimming elegantly by lake shores. It is often confused with the Japanese monster, Kappa.'),
(56,  'Mankey',     'Fighting', NULL,      'Regular', 0.5,  28.0,  'Extremely quick to anger. It could be docile one moment then thrashing away the next instant.'),
(57,  'Primeape',   'Fighting', NULL,      'Regular', 1.0,  32.0,  'Always furious and tenacious to boot. It will not abandon chasing its quarry until it is caught.'),
(58,  'Growlithe',  'Fire',     NULL,      'Regular', 0.7,  19.0,  'Very protective of its territory. It will bark and bite to repel intruders from its space.'),
(59,  'Arcanine',   'Fire',     NULL,      'Regular', 1.9,  155.0, 'A POKéMON that has been admired since the past for its beauty. It runs agilely as if on wings.'),
(60,  'Poliwag',    'Water',    NULL,      'Regular', 0.6,  12.4,  'Its newly grown legs prevent it from running. It appears to prefer swimming than trying to stand.'),
(61,  'Poliwhirl',  'Water',    NULL,      'Regular', 1.0,  20.0,  'Capable of living in or out of water. When out of water, it sweats to keep its body slimy.'),
(62,  'Poliwrath',  'Water',    'Fighting','Regular', 1.3,  54.0,  'An adept swimmer at both the front crawl and breast stroke. Easily overtakes the best human swimmers.'),
(63,  'Abra',       'Psychic',  NULL,      'Regular', 0.9,  19.5,  'Using its ability to read minds, it will identify impending danger and TELEPORT to safety.'),
(64,  'Kadabra',    'Psychic',  NULL,      'Regular', 1.3,  56.5,  'It emits special alpha waves from its body that induce headaches just by being close by.'),
(65,  'Alakazam',   'Psychic',  NULL,      'Regular', 1.5,  48.0,  'Its brain can outperform a supercomputer. Its intelligence quotient is said to be 5,000.'),
(66,  'Machop',     'Fighting', NULL,      'Regular', 0.8,  19.5,  'Loves to build its muscles. It trains in all styles of martial arts to become even stronger.'),
(67,  'Machoke',    'Fighting', NULL,      'Regular', 1.5,  70.5,  'Its muscular body is so powerful, it must wear a power save belt to be able to regulate its motions.'),
(68,  'Machamp',    'Fighting', NULL,      'Regular', 1.6,  130.0, 'Using its heavy muscles, it throws powerful punches that can send the victim clear over the horizon.'),
(69,  'Bellsprout', 'Grass',    'Poison',  'Regular', 0.7,  4.0,   'A carnivorous POKéMON that traps and eats bugs. It uses its root feet to soak up needed moisture.'),
(70,  'Weepinbell', 'Grass',    'Poison',  'Regular', 1.0,  6.4,   'It spits out POISONPOWDER to immobilize the enemy and then finishes it with a spray of ACID.'),
(71,  'Victreebel', 'Grass',    'Poison',  'Regular', 1.7,  15.5,  'Said to live in huge colonies deep in jungles, although no one has ever returned from there.'),
(72,  'Tentacool',  'Water',    'Poison',  'Regular', 0.9,  45.5,  'Drifts in shallow seas. Anglers who hook them by accident are often punished by its stinging acid.'),
(73,  'Tentacruel', 'Water',    'Poison',  'Regular', 1.6,  55.0,  'The tentacles are normally kept short. On hunts, they are extended to ensnare and immobilize prey.'),
(74,  'Geodude',    'Rock',     'Ground',  'Regular', 0.4,  20.0,  'Found in fields and mountains. Mistaking them for boulders, people often step or trip on them.'),
(75,  'Graveler',   'Rock',     'Ground',  'Regular', 1.0,  105.0, 'Rolls down slopes to move. It rolls over any obstacle without slowing or changing its direction.'),
(76,  'Golem',      'Rock',     'Ground',  'Regular', 1.4,  300.0, 'Its boulder-like body is extremely hard. It can easily withstand dynamite blasts without damage.'),
(77,  'Ponyta',     'Fire',     NULL,      'Regular', 1.0,  30.0,  'Its hooves are 10 times harder than diamonds. It can trample anything completely flat in little time.'),
(78,  'Rapidash',   'Fire',     NULL,      'Regular', 1.7,  95.0,  'Very competitive, this POKéMON will chase anything that moves fast in the hopes of racing it.'),
(79,  'Slowpoke',   'Water',    'Psychic', 'Regular', 1.2,  36.0,  'Incredibly slow and dopey. It takes 5 seconds for it to feel pain when under attack.'),
(80,  'Slowbro',    'Water',    'Psychic', 'Regular', 1.6,  78.5,  'The SHELLDER that is latched onto SLOWPOKE''s tail is said to feed on the host''s left over scraps.'),
(81,  'Magnemite',  'Electric', 'Steel',   'Regular', 0.3,  6.0,   'Uses anti-gravity to stay suspended. Appears without warning and uses THUNDER WAVE and similar moves.'),
(82,  'Magneton',   'Electric', 'Steel',   'Regular', 1.0,  60.0,  'Formed by several MAGNEMITEs linked together. They frequently appear when sunspots flare up.'),
(83,  'Farfetch''d','Normal',   'Flying',  'Regular', 0.8,  15.0,  'The sprig of green onions it holds is its weapon. It is used much like a metal sword.'),
(84,  'Doduo',      'Normal',   'Flying',  'Regular', 1.4,  39.2,  'A bird that makes up for its poor flying with its fast foot speed. Leaves giant footprints.'),
(85,  'Dodrio',     'Normal',   'Flying',  'Regular', 1.8,  85.2,  'Uses its three brains to execute complex plans. While two heads sleep, one head stays awake.'),
(86,  'Seel',       'Water',    NULL,      'Regular', 1.1,  90.0,  'The protruding horn on its head is very hard. It is used for bashing through thick ice.'),
(87,  'Dewgong',    'Water',    'Ice',     'Regular', 1.7,  120.0, 'Stores thermal energy in its body. Swims at a steady 8 knots even in intensely cold waters.'),
(88,  'Grimer',     'Poison',   NULL,      'Regular', 0.9,  30.0,  'Appears in filthy areas. Thrives by sucking up polluted sludge that is pumped out of factories.'),
(89,  'Muk',        'Poison',   NULL,      'Regular', 1.2,  30.0,  'Thickly covered with a filthy, vile sludge. It is so toxic, even its footprints contain poison.'),
(90,  'Shellder',   'Water',    NULL,      'Regular', 0.3,  4.0,   'Its hard shell repels any kind of attack. It is vulnerable only when its shell is open.'),
(91,  'Cloyster',   'Water',    'Ice',     'Regular', 1.5,  132.5, 'When attacked, it launches its horns in quick volleys. Its innards have never been seen.'),
(92,  'Gastly',     'Ghost',    'Poison',  'Regular', 1.3,  0.1,   'Almost invisible, this gaseous POKéMON cloaks the target and puts it to sleep without notice.'),
(93,  'Haunter',    'Ghost',    'Poison',  'Regular', 1.6,  0.1,   'Because of its ability to slip through block walls, it is said to be from another dimension.'),
(94,  'Gengar',     'Ghost',    'Poison',  'Regular', 1.5,  40.5,  'Under a full moon, this POKéMON likes to mimic the shadows of people and laugh at their fright.'),
(95,  'Onix',       'Rock',     'Ground',  'Regular', 8.8,  210.0, 'As it grows, the stone portions of its body harden to become similar to a diamond, but colored black.'),
(96,  'Drowzee',    'Psychic',  NULL,      'Regular', 1.0,  32.4,  'Puts enemies to sleep then eats their dreams. Occasionally gets sick from eating bad dreams.'),
(97,  'Hypno',      'Psychic',  NULL,      'Regular', 1.6,  75.6,  'When it locks eyes with an enemy, it will use a mix of PSI moves such as HYPNOSIS and CONFUSION.'),
(98,  'Krabby',     'Water',    NULL,      'Regular', 0.4,  6.5,   'Its pincers are not only powerful weapons, they are used for balance when walking sideways.'),
(99,  'Kingler',    'Water',    NULL,      'Regular', 1.3,  60.0,  'The large pincer has 10000 hp of crushing power. However, its huge size makes it unwieldy to use.'),
(100, 'Voltorb',    'Electric', NULL,      'Regular', 0.5,  10.4,  'Usually found in power plants. Easily mistaken for a POKé BALL, they have zapped many people.'),
(101, 'Electrode',  'Electric', NULL,      'Regular', 1.2,  66.6,  'It stores electric energy under very high pressure. It often explodes with little or no provocation.'),
(102, 'Exeggcute',  'Grass',    'Psychic', 'Regular', 0.4,  2.5,   'Often mistaken for eggs. When disturbed, they quickly gather and attack in swarms.'),
(103, 'Exeggutor',  'Grass',    'Psychic', 'Regular', 2.0,  120.0, 'Legend has it that on rare occasions, one of its heads will drop off and continue on as an EXEGGCUTE.'),
(104, 'Cubone',     'Ground',   NULL,      'Regular', 0.4,  6.5,   'Because it never removes its skull helmet, no one has ever seen this POKéMON''s real face.'),
(105, 'Marowak',    'Ground',   NULL,      'Regular', 1.0,  45.0,  'The bone it holds is its key weapon. It throws the bone skillfully like a boomerang to KO targets.'),
(106, 'Hitmonlee',  'Fighting', NULL,      'Regular', 1.5,  49.8,  'When in a hurry, its legs lengthen progressively. It runs smoothly with extra long, loping strides.'),
(107, 'Hitmonchan', 'Fighting', NULL,      'Regular', 1.4,  50.2,  'While apparently doing nothing, it fires punches in lightning fast volleys that are impossible to see.'),
(108, 'Lickitung',  'Normal',   NULL,      'Regular', 1.2,  65.5,  'Its tongue can be extended like a chameleon''s. It leaves a tingling sensation when it licks enemies.'),
(109, 'Koffing',    'Poison',   NULL,      'Regular', 0.6,  1.0,   'Because it stores several kinds of toxic gases in its body, it is prone to exploding without warning.'),
(110, 'Weezing',    'Poison',   NULL,      'Regular', 1.2,  9.5,   'Where two kinds of poison gases meet, 2 KOFFINGs can fuse into a WEEZING over many years.'),
(111, 'Rhyhorn',    'Ground',   'Rock',    'Regular', 1.0,  115.0, 'Its massive bones are 1000 times harder than human bones. It can easily knock a trailer flying.'),
(112, 'Rhydon',     'Ground',   'Rock',    'Regular', 1.9,  120.0, 'Protected by an armor-like hide, it is capable of living in molten lava of 3,600 degrees.'),
(113, 'Chansey',    'Normal',   NULL,      'Regular', 1.1,  34.6,  'A rare and elusive POKéMON that is said to bring happiness to those who manage to get it.'),
(114, 'Tangela',    'Grass',    NULL,      'Regular', 1.0,  35.0,  'The whole body is swathed with wide vines that are similar to seaweed. Its vines shake as it walks.'),
(115, 'Kangaskhan', 'Normal',   NULL,      'Regular', 2.2,  80.0,  'The infant rarely ventures out of its mother''s protective pouch until it is 3 years old.'),
(116, 'Horsea',     'Water',    NULL,      'Regular', 0.4,  8.0,   'Known to shoot down flying bugs with precision blasts of ink from the surface of the water.'),
(117, 'Seadra',     'Water',    NULL,      'Regular', 1.2,  25.0,  'Capable of swimming backwards by rapidly flapping its wing-like pectoral fins and stout tail.'),
(118, 'Goldeen',    'Water',    NULL,      'Regular', 0.6,  15.0,  'Its tail fin billows like an elegant ballroom dress, giving it the nickname of the Water Queen.'),
(119, 'Seaking',    'Water',    NULL,      'Regular', 1.3,  39.0,  'In the autumn spawning season, they can be seen swimming powerfully up rivers and creeks.'),
(120, 'Staryu',     'Water',    NULL,      'Regular', 0.8,  34.5,  'An enigmatic POKéMON that can effortlessly regenerate any appendage it loses in battle.'),
(121, 'Starmie',    'Water',    'Psychic', 'Regular', 1.1,  80.0,  'Its central core glows with the seven colors of the rainbow. Some people value the core as a gem.'),
(122, 'Mr. Mime',   'Psychic',  'Fairy',   'Regular', 1.3,  54.5,  'If interrupted while it is miming, it will slap around the offender with its broad hands.'),
(123, 'Scyther',    'Bug',      'Flying',  'Regular', 1.5,  56.0,  'With ninja-like agility and speed, it can create the illusion that there is more than one.'),
(124, 'Jynx',       'Ice',      'Psychic', 'Regular', 1.4,  40.6,  'It seductively wiggles its hips as it walks. It can cause people to dance in unison with it.'),
(125, 'Electabuzz', 'Electric', NULL,      'Regular', 1.1,  30.0,  'Normally found near power plants, they can wander away and cause major blackouts in cities.'),
(126, 'Magmar',     'Fire',     NULL,      'Regular', 1.3,  44.5,  'Its body always burns with an orange glow that enables it to hide perfectly among flames.'),
(127, 'Pinsir',     'Bug',      NULL,      'Regular', 1.5,  55.0,  'If it fails to crush the victim in its pincers, it will swing it around and toss it hard.'),
(128, 'Tauros',     'Normal',   NULL,      'Regular', 1.4,  88.4,  'When it targets an enemy, it charges furiously while whipping its body with its long tails.'),
(129, 'Magikarp',   'Water',    NULL,      'Regular', 0.9,  10.0,  'In the distant past, it was somewhat stronger than the horribly weak descendants that exist today.'),
(130, 'Gyarados',   'Water',    'Flying',  'Regular', 6.5,  235.0, 'Rarely seen in the wild. Huge and vicious, it is capable of destroying entire cities in a rage.'),
(131, 'Lapras',     'Water',    'Ice',     'Regular', 2.5,  220.0, 'A POKéMON that has been overhunted almost to extinction. It can ferry people across the water.'),
(132, 'Ditto',      'Normal',   NULL,      'Regular', 0.3,  4.0,   'Capable of copying an enemy''s genetic code to instantly transform itself into a duplicate of the enemy.'),
(133, 'Eevee',      'Normal',   NULL,      'Regular', 0.3,  6.5,   'Its genetic code is irregular. It may mutate if it is exposed to radiation from element STONEs.'),
(134, 'Vaporeon',   'Water',    NULL,      'Regular', 1.0,  29.0,  'Lives close to water. Its long tail is ridged with a fin which is often mistaken for a mermaid''s.'),
(135, 'Jolteon',    'Electric', NULL,      'Regular', 0.8,  24.5,  'It accumulates negative ions in the atmosphere to blast out 10000-volt lightning bolts.'),
(136, 'Flareon',    'Fire',     NULL,      'Regular', 0.9,  25.0,  'When storing thermal energy in its body, its temperature could soar to over 1600 degrees.'),
(137, 'Porygon',    'Normal',   NULL,      'Regular', 0.8,  36.5,  'A POKéMON that consists entirely of programming code. Capable of moving freely in cyberspace.'),
(138, 'Omanyte',    'Rock',     'Water',   'Fossil', 0.4,  7.5,   'Although long extinct, in rare cases, it can be genetically resurrected from fossils.'),
(139, 'Omastar',    'Rock',     'Water',   'Fossil', 1.0,  35.0,  'A prehistoric POKéMON that died out when its heavy shell made it impossible to catch prey.'),
(140, 'Kabuto',     'Rock',     'Water',   'Fossil', 0.5,  11.5,  'A POKéMON that was resurrected from a fossil found in what was once the ocean floor eons ago.'),
(141, 'Kabutops',   'Rock',     'Water',   'Fossil', 1.3,  40.5,  'Its sleek shape is perfect for swimming. It slashes prey with its claws and drains the body fluids.'),
(142, 'Aerodactyl', 'Rock',     'Flying',  'Fossil', 1.8,  59.0,  'A ferocious, prehistoric POKéMON that goes for the enemy''s throat with its serrated saw-like fangs.'),
(143, 'Snorlax',    'Normal',   NULL,      'Regular', 2.1,  460.0, 'Very lazy. Just eats and sleeps. As its rotund bulk builds, it becomes steadily more slothful.'),
(144, 'Articuno',   'Ice',      'Flying',  'Legendary', 1.7,  55.4,  'A legendary bird POKéMON that is said to appear to doomed people who are lost in icy mountains.'),
(145, 'Zapdos',     'Electric', 'Flying',  'Legendary', 1.6,  52.6,  'A legendary bird POKéMON that is said to appear from clouds while dropping enormous lightning bolts.'),
(146, 'Moltres',    'Fire',     'Flying',  'Legendary', 2.0,  60.0,  'Known as the legendary bird of fire. Every flap of its wings creates a dazzling flash of flames.'),
(147, 'Dratini',    'Dragon',   NULL,      'Pseudo-Legendary', 1.8,  3.3,   'Long considered a mythical POKéMON until recently when a small colony was found living underwater.'),
(148, 'Dragonair',  'Dragon',   NULL,      'Pseudo-Legendary', 4.0,  16.5,  'A mystical POKéMON that exudes a gentle aura. Has the ability to change climate conditions.'),
(149, 'Dragonite',  'Dragon',   'Flying',  'Pseudo-Legendary', 2.2,  210.0, 'An extremely rarely seen marine POKéMON. Its intelligence is said to match that of humans.'),
(150, 'Mewtwo',     'Psychic',  NULL,      'Legendary', 2.0,  122.0, 'It was created by a scientist after years of horrific gene splicing and DNA engineering experiments.'),
(151, 'Mew',        'Psychic',  NULL,      'Mythical', 0.4,  4.0,   'So rare that it is still said to be a mirage by many experts. Only a few people have seen it worldwide.'),
(152, 'Chikorita',  'Grass',    NULL,      'Starter', 0.9,  6.4,   'A sweet aroma gently wafts from the leaf on its head. It is docile and loves to soak up the sun''s rays.'),
(153, 'Bayleef',    'Grass',    NULL,      'Starter', 1.2,  15.8,  'The scent of spices comes from around its neck. Somehow, sniffing it makes you want to fight.'),
(154, 'Meganium',   'Grass',    NULL,      'Starter', 1.8,  100.5, 'The aroma that rises from its petals contains a substance that calms aggressive feelings.'),
(155, 'Cyndaquil',  'Fire',     NULL,      'Starter', 0.5,  7.9,   'It is timid, and always curls itself up in a ball. If attacked, it flares up its back for protection.'),
(156, 'Quilava',    'Fire',     NULL,      'Starter', 0.9,  19.0,  'Be careful if it turns its back during battle. It means that it will attack with the fire on its back.'),
(157, 'Typhlosion', 'Fire',     NULL,      'Starter', 1.7,  79.5,  'If its rage peaks, it becomes so hot that anything that touches it will instantly go up in flames.'),
(158, 'Totodile',   'Water',    NULL,      'Starter', 0.6,  9.5,   'Its well-developed jaws are powerful and capable of crushing anything. Even its trainer must be careful.'),
(159, 'Croconaw',   'Water',    NULL,      'Starter', 1.1,  25.0,  'If it loses a fang, a new one grows back in its place. There are always 48 fangs lining its mouth.'),
(160, 'Feraligatr', 'Water',    NULL,      'Starter', 2.3,  88.8,  'When it bites with its massive and powerful jaws, it shakes its head and savagely tears its victim up.'),
(161, 'Sentret',    'Normal',   NULL,      'Regular', 0.8,  6.0,   'A very cautious POKéMON, it raises itself up using its tail to get a better view of its surroundings.'),
(162, 'Furret',     'Normal',   NULL,      'Regular', 1.8,  32.5,  'It makes a nest to suit its long and skinny body. The nest is impossible for other POKéMON to enter.'),
(163, 'Hoothoot',   'Normal',   'Flying',  'Regular', 0.7,  21.2,  'It always stands on one foot. It changes feet so fast, the movement can rarely be seen.'),
(164, 'Noctowl',    'Normal',   'Flying',  'Regular', 1.6,  40.8,  'Its eyes are specially adapted. They concentrate even faint light and enable it to see in the dark.'),
(165, 'Ledyba',     'Bug',      'Flying',  'Regular', 1.0,  10.8,  'It is very timid. It will be afraid to move if it is alone. But it will be active if it is in a group.'),
(166, 'Ledian',     'Bug',      'Flying',  'Regular', 1.4,  35.6,  'When the stars flicker in the night sky, it flutters about, scattering a glowing powder.'),
(167, 'Spinarak',   'Bug',      'Poison',  'Regular', 0.5,  8.5,   'It lies still in the same pose for days in its web, waiting for its unsuspecting prey to wander close.'),
(168, 'Ariados',    'Bug',      'Poison',  'Regular', 1.1,  33.5,  'It spins string not only from its rear but also from its mouth. It is hard to tell which end is which.'),
(169, 'Crobat',     'Poison',   'Flying',  'Regular', 1.8,  75.0,  'It flies so silently through the dark on its four wings that it may not be noticed even when nearby.'),
(170, 'Chinchou',   'Water',    'Electric','Regular', 0.5,  12.0,  'It shoots positive and negative electricity between the tips of its two antennae and zaps its enemies.'),
(171, 'Lanturn',    'Water',    'Electric','Regular', 1.2,  22.5,  'The light it emits is so bright that it can illuminate the sea''s surface from a depth of over three miles.'),
(172, 'Pichu',      'Electric', NULL,      'Regular', 0.3,  2.0,   'It is not yet skilled at storing electricity. It may send out a jolt if amused or startled.'),
(173, 'Cleffa',     'Fairy',    NULL,      'Regular', 0.3,  3.0,   'Because of its unusual, star-like silhouette, people believe that it came here on a meteor.'),
(174, 'Igglybuff',  'Normal',   'Fairy',   'Regular', 0.3,  1.0,   'It has a very soft body. If it starts to roll, it will bounce all over and be impossible to stop.'),
(175, 'Togepi',     'Fairy',    NULL,      'Regular', 0.3,  1.5,   'The shell seems to be filled with joy. It is said that it will share good luck when treated kindly.'),
(176, 'Togetic',    'Fairy',    'Flying',  'Regular', 0.6,  3.2,   'They say that it will appear before kindhearted, caring people and shower them with happiness.'),
(177, 'Natu',       'Psychic',  'Flying',  'Regular', 0.2,  2.0,   'Because its wings aren''t yet fully grown, it has to hop to get around. It is always staring at something.'),
(178, 'Xatu',       'Psychic',  'Flying',  'Regular', 1.5,  15.0,  'They say that it stays still and quiet because it is seeing both the past and future at the same time.'),
(179, 'Mareep',     'Electric', NULL,      'Regular', 0.6,  7.8,   'If static electricity builds in its body, its fleece doubles in volume. Touching it will shock you.'),
(180, 'Flaaffy',    'Electric', NULL,      'Regular', 0.8,  13.3,  'As a result of storing too much electricity, it developed patches where even downy wool won''t grow.'),
(181, 'Ampharos',   'Electric', NULL,      'Regular', 1.4,  61.5,  'The tail''s tip shines brightly and can be seen from far away. It acts as a beacon for lost people.'),
(182, 'Bellossom',  'Grass',    NULL,      'Regular', 0.4,  5.8,   'BELLOSSOM gather at times and appear to dance. They say that the dance is a ritual to summon the sun.'),
(183, 'Marill',     'Water',    'Fairy',   'Regular', 0.4,  8.5,   'The tip of its tail, which contains oil that is lighter than water, lets it swim without drowning.'),
(184, 'Azumarill',  'Water',    'Fairy',   'Regular', 0.8,  28.5,  'By keeping still and listening intently, it can tell what is in even wild, fast-moving rivers.'),
(185, 'Sudowoodo',  'Rock',     NULL,      'Regular', 1.2,  38.0,  'Although it always pretends to be a tree, its composition appears to be closer to a rock than a plant.'),
(186, 'Politoed',   'Water',    NULL,      'Regular', 1.1,  33.9,  'If POLIWAG and POLIWHIRL hear its echoing cry, they respond by gathering from far and wide.'),
(187, 'Hoppip',     'Grass',    'Flying',  'Regular', 0.4,  0.5,   'To keep from being blown away by the wind, they gather in clusters. They do enjoy gentle breezes, though.'),
(188, 'Skiploom',   'Grass',    'Flying',  'Regular', 0.6,  1.0,   'The bloom on top of its head opens and closes as the temperature fluctuates up and down.'),
(189, 'Jumpluff',   'Grass',    'Flying',  'Regular', 0.8,  3.0,   'Once it catches the wind, it deftly controls its cotton-puff spores to float, even around the world.'),
(190, 'Aipom',      'Normal',   NULL,      'Regular', 0.8,  11.5,  'Its tail is so powerful that it can use it to grab a tree branch and hold itself up in the air.'),
(191, 'Sunkern',    'Grass',    NULL,      'Regular', 0.3,  1.8,   'It may drop out of the sky suddenly. If attacked by a SPEAROW, it will violently shake its leaves.'),
(192, 'Sunflora',   'Grass',    NULL,      'Regular', 0.8,  8.5,   'It converts sunlight into energy. In the darkness after sunset, it closes its petals and becomes still.'),
(193, 'Yanma',      'Bug',      'Flying',  'Regular', 1.2,  38.0,  'If it flaps its wings really fast, it can generate shock waves that will shatter windows in the area.'),
(194, 'Wooper',     'Water',    'Ground',  'Regular', 0.4,  8.5,   'This POKéMON lives in cold water. It will leave the water to search for food when it gets cold outside.'),
(195, 'Quagsire',   'Water',    'Ground',  'Regular', 1.4,  75.0,  'This carefree POKéMON has an easy-going nature. While swimming, it always bumps into boat hulls.'),
(196, 'Espeon',     'Psychic',  NULL,      'Regular', 0.9,  26.5,  'It uses the fine hair that covers its body to sense air currents and predict its enemy''s actions.'),
(197, 'Umbreon',    'Dark',     NULL,      'Regular', 1.0,  27.0,  'When agitated, this POKéMON protects itself by spraying poisonous sweat from its pores.'),
(198, 'Murkrow',    'Dark',     'Flying',  'Regular', 0.5,  2.1,   'Feared and loathed by many, it is believed to bring misfortune to all those who see it at night.'),
(199, 'Slowking',   'Water',    'Psychic', 'Regular', 2.0,  79.5,  'It has incredible intellect and intuition. Whatever the situation, it remains calm and collected.'),
(200, 'Misdreavus', 'Ghost',    NULL,      'Regular', 0.7,  1.0,   'It likes playing tricks such as screaming and wailing to startle people at night.'),
(201, 'Unown',      'Psychic',  NULL,      'Regular', 0.5,  5.0,   'Their shapes look like hieroglyphs on ancient tablets. It is said that the two are somehow related.'),
(202, 'Wobbuffet',  'Psychic',  NULL,      'Regular', 1.3,  28.5,  'It hates light and shock. If attacked, it inflates its body to pump up its counterstrike.'),
(203, 'Girafarig',  'Normal',   'Psychic', 'Regular', 1.5,  41.5,  'Its tail has a small brain of its own. Beware! If you get close, it may react to your scent and bite.'),
(204, 'Pineco',     'Bug',      NULL,      'Regular', 0.6,  7.2,   'It likes to make its shell thicker by adding layers of tree bark. The additional weight doesn''t bother it.'),
(205, 'Forretress', 'Bug',      'Steel',   'Regular', 1.2,  125.8, 'Its entire body is shielded by a steel-hard shell. What lurks inside the armor is a total mystery.'),
(206, 'Dunsparce',  'Normal',   NULL,      'Regular', 1.5,  14.0,  'When spotted, this POKéMON escapes backward by furiously boring into the ground with its tail.'),
(207, 'Gligar',     'Ground',   'Flying',  'Regular', 1.1,  64.8,  'It flies straight at its target''s face then clamps down on the startled victim to inject poison.'),
(208, 'Steelix',    'Steel',    'Ground',  'Regular', 9.2,  400.0, 'Its body has been compressed deep under the ground. As a result, it is even harder than a diamond.'),
(209, 'Snubbull',   'Fairy',    NULL,      'Regular', 0.6,  7.8,   'Although it looks frightening, it is actually kind and affectionate. It is very popular among women.'),
(210, 'Granbull',   'Fairy',    NULL,      'Regular', 1.4,  48.7,  'It is actually timid and easily spooked. If attacked, it flails about to fend off its attacker.'),
(211, 'Qwilfish',   'Water',    'Poison',  'Regular', 0.5,  3.9,   'To fire its poison spikes, it must inflate its body by drinking over 2.6 gallons of water all at once.'),
(212, 'Scizor',     'Bug',      'Steel',   'Regular', 1.8,  118.0, 'It swings its eye-patterned pincers up to scare its foes. This makes it look like it has three heads.'),
(213, 'Shuckle',    'Bug',      'Rock',    'Regular', 0.6,  20.5,  'The BERRIES it stores in its vase-like shell decompose and become a gooey liquid.'),
(214, 'Heracross',  'Bug',      'Fighting','Regular', 1.5,  54.0,  'This powerful POKéMON thrusts its prized horn under its enemies'' bellies then lifts and throws them.'),
(215, 'Sneasel',    'Dark',     'Ice',     'Regular', 0.9,  28.0,  'Its paws conceal sharp claws. If attacked, it suddenly extends the claws and startles its enemy.'),
(216, 'Teddiursa',  'Normal',   NULL,      'Regular', 0.6,  8.8,   'If it finds honey, its crescent mark glows. It always licks its paws because they are soaked with honey.'),
(217, 'Ursaring',   'Normal',   NULL,      'Regular', 1.8,  125.8, 'Although it is a good climber, it prefers to snap trees with its forelegs and eat fallen BERRIES.'),
(218, 'Slugma',     'Fire',     NULL,      'Regular', 0.7,  35.0,  'It never sleeps. It has to keep moving because if it stopped, its magma body would cool and harden.'),
(219, 'Magcargo',   'Fire',     'Rock',    'Regular', 0.8,  55.0,  'The shell on its back is just skin that has cooled and hardened. It breaks easily with a slight touch.'),
(220, 'Swinub',     'Ice',      'Ground',  'Regular', 0.4,  6.5,   'It rubs its snout on the ground to find and dig up food. It sometimes discovers hot springs.'),
(221, 'Piloswine',  'Ice',      'Ground',  'Regular', 1.1,  55.8,  'Because the long hair all over its body obscures its sight, it just keeps charging repeatedly.'),
(222, 'Corsola',    'Water',    'Rock',    'Regular', 0.6,  5.0,   'It continuously sheds and grows. The tip of its head is prized as a treasure for its beauty.'),
(223, 'Remoraid',   'Water',    NULL,      'Regular', 0.6,  12.0,  'It has superb accuracy. The water it shoots out can strike even moving prey from more than 300 feet.'),
(224, 'Octillery',  'Water',    NULL,      'Regular', 0.9,  28.5,  'It traps enemies with its suction-cupped tentacles then smashes them with its rock-hard head.'),
(225, 'Delibird',   'Ice',      'Flying',  'Regular', 0.9,  16.0,  'It carries food all day long. There are tales about lost people who were saved by the food it had.'),
(226, 'Mantine',    'Water',    'Flying',  'Regular', 2.1,  220.0, 'As it majestically swims, it doesn''t care if REMORAID attach to it for scavenging its leftovers.'),
(227, 'Skarmory',   'Steel',    'Flying',  'Regular', 1.7,  50.5,  'Its sturdy wings look heavy, but they are actually hollow and light, allowing it to fly freely in the sky.'),
(228, 'Houndour',   'Dark',     'Fire',    'Regular', 0.6,  10.8,  'It uses different kinds of cries for communicating with others of its kind and for pursuing its prey.'),
(229, 'Houndoom',   'Dark',     'Fire',    'Regular', 1.4,  35.0,  'If you are burned by the flames it shoots from its mouth, the pain will never go away.'),
(230, 'Kingdra',    'Water',    'Dragon',  'Regular', 1.8,  152.0, 'It is said that it usually hides in underwater caves. It can create whirlpools by yawning.'),
(231, 'Phanpy',     'Ground',   NULL,      'Regular', 0.5,  33.5,  'It swings its long snout around playfully, but because it is so strong, that can be dangerous.'),
(232, 'Donphan',    'Ground',   NULL,      'Regular', 1.1,  120.0, 'It has sharp, hard tusks and a rugged hide. Its TACKLE is strong enough to knock down a house.'),
(233, 'Porygon2',   'Normal',   NULL,      'Regular', 0.6,  32.5,  'This upgraded version of PORYGON is designed for space exploration. It can''t fly, though.'),
(234, 'Stantler',   'Normal',   NULL,      'Regular', 1.4,  71.2,  'The curved antlers subtly change the flow of air to create a strange space where reality is distorted.'),
(235, 'Smeargle',   'Normal',   NULL,      'Regular', 1.2,  58.0,  'A special fluid oozes from the tip of its tail. It paints the fluid everywhere to mark its territory.'),
(236, 'Tyrogue',    'Fighting', NULL,      'Regular', 0.7,  21.0,  'It is always bursting with energy. To make itself stronger, it keeps on fighting even if it loses.'),
(237, 'Hitmontop',  'Fighting', NULL,      'Regular', 1.4,  48.0,  'If you become enchanted by its smooth, elegant, dance-like kicks, you may get drilled hard.'),
(238, 'Smoochum',   'Ice',      'Psychic', 'Regular', 0.4,  6.0,   'Its lips are the most sensitive parts on its body. It always uses its lips first to examine things.'),
(239, 'Elekid',     'Electric', NULL,      'Regular', 0.6,  23.5,  'It rotates its arms to generate electricity, but it tires easily, so it charges up only a little bit.'),
(240, 'Magby',      'Fire',     NULL,      'Regular', 0.7,  21.4,  'Each and every time it inhales and exhales, hot embers dribble out of its mouth and nostrils.'),
(241, 'Miltank',    'Normal',   NULL,      'Regular', 1.2,  75.5,  'Its milk is packed with nutrition, making it the ultimate beverage for the sick or weary.'),
(242, 'Blissey',    'Normal',   NULL,      'Regular',  1.5,  46.8,  'Anyone who takes even one bite of BLISSEY''s egg becomes unfailingly caring and pleasant to everyone.'),
(243, 'Raikou',     'Electric', NULL,      'Legendary', 1.9,  178.0, 'The rain clouds it carries let it fire thunderbolts at will. They say that it descended with lightning.'),
(244, 'Entei',      'Fire',     NULL,      'Legendary', 2.1,  198.0, 'Volcanoes erupt when it barks. Unable to restrain its extreme power, it races headlong around the land.'),
(245, 'Suicune',    'Water',    NULL,      'Legendary', 2.0,  187.0, 'Said to be the reincarnation of north winds, it can instantly purify filthy, murky water.'),
(246, 'Larvitar',   'Rock',     'Ground',  'Pseudo-Legendary', 0.6,  72.0,  'It feeds on soil. After it has eaten a large mountain, it will fall asleep so it can grow.'),
(247, 'Pupitar',    'Rock',     'Ground',  'Pseudo-Legendary', 1.2,  152.0, 'Its shell is as hard as sheet rock, and it is also very strong. Its THRASHing can topple a mountain.'),
(248, 'Tyranitar',  'Rock',     'Dark',    'Pseudo-Legendary', 2.0,  202.0, 'Its body can''t be harmed by any sort of attack, so it is very eager to make challenges against enemies.'),
(249, 'Lugia',      'Psychic',  'Flying',  'Legendary', 5.2,  216.0, 'It is said that it quietly spends its time deep at the bottom of the sea because its powers are too strong.'),
(250, 'Ho-Oh',      'Fire',     'Flying',  'Legendary', 3.8,  199.0, 'Legends claim this POKéMON flies the world''s skies continuously on its magnificent seven-colored wings.'),
(251, 'Celebi',     'Psychic',  'Grass',   'Mythical', 0.6,  5.0,   'This POKéMON wanders across time. Grass and trees flourish in the forests in which it has appeared.');

-- ---------------------------------------------------------------------------
-- Data: pokemon_location
-- ---------------------------------------------------------------------------
INSERT INTO pokemon_location
(pokedex_num, location_code, encounter_method, time_of_day, spawn_rate, min_level, max_level) VALUES
(19,  'LOC024', 'Walking',            'Night',       40.00, 3,  4),   -- Rattata, Johto Route 30
(129, 'LOC025', 'Fishing (Old Rod)',  'Any',         85.00, 10, 10),  -- Magikarp, Johto Route 31
(16,  'LOC012', 'Walking',            'Morning/Day', 45.00, 2,  4),   -- Pidgey, Kanto Route 1
(25,  'LOC013', 'Walking',            'Any',         5.00,  4,  4),   -- Pikachu, Kanto Route 2
(41,  'LOC014', 'Walking',            'Night',       30.00, 5,  5),   -- Zubat, Kanto Route 3
(35,  'LOC019', 'Cave',               'Any',         5.00,  8,  8),   -- Clefairy, Mt. Moon
(41,  'LOC020', 'Cave',               'Any',         10.00, 10, 10),  -- Zubat, Rock Tunnel (B1F)
(163, 'LOC023', 'Walking',            'Night',       85.00, 2,  4),   -- Hoothoot, Johto Route 29
(72,  'LOC026', 'Surfing',            'Any',         60.00, 15, 19),  -- Tentacool, Johto Route 32
(54,  'LOC027', 'Surfing',            'Any',         90.00, 10, 19),  -- Psyduck, Ilex Forest
(129, 'LOC016', 'Fishing (Good Rod)', 'Any',         35.00, 20, 20),  -- Magikarp, Kanto Route 22
(118, 'LOC017', 'Surfing',            'Any',         90.00, 5,  14),  -- Goldeen, Kanto Route 24
(74,  'LOC028', 'Cave',               'Any',         30.00, 6,  6),   -- Geodude, Union Cave
(74,  'LOC029', 'Cave',               'Any',         60.00, 2,  4),   -- Geodude, Dark Cave (Route 31 side)
(129, 'LOC032', 'Fishing (Old Rod)',  'Any',         100.00, 10, 10); -- Magikarp, Lake of Rage

-- ---------------------------------------------------------------------------
-- Data: users
-- ---------------------------------------------------------------------------

INSERT INTO users (last_name, first_name, hometown, registration_date) VALUES
('Ketchum',  'Ash',   'Pallet Town',   '2026-11-23'),
('Oak',      'Gary',  'Pallet Town',   '2026-11-23'),
('Waterflower', 'Misty', 'Cerulean City', '2026-11-23'),
('Pogi',      'Ice', 'Littleroot Town', '2026-11-23'),
('Kua',       'Keith Isaac', 'Pasay City', '2026-11-23'),
('Dela Cruz', 'Robin Luis', 'Laguna', '2026-11-23'),
('Manoos', 'Bien Gabriel', 'Laguna', '2026-11-23'),
('James', 'Lebron', 'Cleveland', '2026-11-23'),
('Doe', 'Jane', 'Malate', '2026-11-23'),
('Crespo', 'Carl Ayrton', 'Visayas', '2026-11-23');

-- ---------------------------------------------------------------------------
-- Data: user_target (10 records; one Pokemon per user)
-- ---------------------------------------------------------------------------
INSERT INTO user_target (user_id, pokedex_num, date_targeted) VALUES
(1, 25,  '2026-11-23'), -- Ash - Pikachu
(2, 9,   '2026-11-23'), -- Gary - Blastoise
(3, 118, '2026-11-23'), -- Misty - Goldeen
(4, 54,  '2026-11-23'), -- Ice - Psyduck
(5, 147, '2026-11-23'), -- Keith - Dratini
(6, 150, '2026-11-23'), -- Robin - Mewtwo
(7, 151, '2026-11-23'), -- Bien - Mew
(8, 251, '2026-11-23'), -- Lebron - Celebi
(9, 201, '2026-11-23'), -- Jane - Unown
(10, 1,  '2026-11-23'); -- Carl - Bulbasaur

-- ---------------------------------------------------------------------------
-- Data: user_caught (10 records; one Pokemon per user)
-- ---------------------------------------------------------------------------
INSERT INTO user_caught (user_id, pokedex_num, date_caught) VALUES
(1, 25,  '2026-11-24'), -- Ash - Pikachu
(2, 9,   '2026-11-24'), -- Gary - Blastoise
(3, 118, '2026-11-24'), -- Misty - Goldeen
(4, 54,  '2026-11-24'), -- Ice - Psyduck
(5, 147, '2026-11-24'), -- Keith - Dratini
(6, 150, '2026-11-24'), -- Robin - Mewtwo
(7, 151, '2026-11-24'), -- Bien - Mew
(8, 251, '2026-11-24'), -- Lebron - Celebi
(9, 201, '2026-11-24'), -- Jane - Unown
(10, 1,  '2026-11-24'); -- Carl - Bulbasaur
