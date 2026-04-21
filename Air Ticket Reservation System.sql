# Group Members: Anemka Lydia Legbara all8544 and Adama Diallo ahd9475
# Airline
CREATE TABLE Airline (
    airline_name VARCHAR(50) PRIMARY KEY
);
 
# Airport
CREATE TABLE Airport (
    airport_code CHAR(3)    PRIMARY KEY,
    city         VARCHAR(50) NOT NULL,
    country      VARCHAR(50) NOT NULL,
    type         ENUM('domestic', 'international', 'both') NOT NULL
);
 
# Airplane
CREATE TABLE Airplane (
    airline_name     VARCHAR(50)  NOT NULL,
    airplane_id      VARCHAR(20)  NOT NULL,
    num_seats        INT          NOT NULL,
    mfg_company      VARCHAR(100) NOT NULL,
    mfg_date         DATE         NOT NULL,
    PRIMARY KEY (airline_name, airplane_id),
    FOREIGN KEY (airline_name) REFERENCES Airline(airline_name)
);
 
# Flight
CREATE TABLE Flight (
    airline_name       VARCHAR(50)   NOT NULL,
    flight_number      VARCHAR(10)   NOT NULL,
    departure_dt       DATETIME      NOT NULL,
    departure_airport  CHAR(3)       NOT NULL,
    arrival_airport    CHAR(3)       NOT NULL,
    arrival_dt         DATETIME      NOT NULL,
    base_price         DECIMAL(10,2) NOT NULL,
    status             ENUM('on-time', 'delayed') NOT NULL DEFAULT 'on-time',
    airplane_id        VARCHAR(20)   NOT NULL,
    PRIMARY KEY (airline_name, flight_number, departure_dt),
    FOREIGN KEY (airline_name)      REFERENCES Airline(airline_name),
    FOREIGN KEY (departure_airport) REFERENCES Airport(airport_code),
    FOREIGN KEY (arrival_airport)   REFERENCES Airport(airport_code),
    FOREIGN KEY (airline_name, airplane_id) REFERENCES Airplane(airline_name, airplane_id)
);
 
# Customer
CREATE TABLE Customer (
    email            VARCHAR(100) PRIMARY KEY,
    name             VARCHAR(100) NOT NULL,
    password         CHAR(32)     NOT NULL,
    building_number  VARCHAR(10),
    street           VARCHAR(100),
    city             VARCHAR(50),
    state            VARCHAR(50),
    phone_number     VARCHAR(20),
    passport_number  VARCHAR(20)  NOT NULL,
    passport_expiry  DATE         NOT NULL,
    passport_country VARCHAR(50)  NOT NULL,
    date_of_birth    DATE         NOT NULL
);
 
# Ticket
CREATE TABLE Ticket (
    ticket_id      INT          PRIMARY KEY AUTO_INCREMENT,
    customer_email VARCHAR(100) NOT NULL,
    airline_name   VARCHAR(50)  NOT NULL,
    flight_number  VARCHAR(10)  NOT NULL,
    departure_dt   DATETIME     NOT NULL,
    card_type      ENUM('credit', 'debit') NOT NULL,
    card_number    VARCHAR(20)  NOT NULL,
    name_on_card   VARCHAR(100) NOT NULL,
    expiry_date    DATE         NOT NULL,
    purchase_dt    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_email) REFERENCES Customer(email),
    FOREIGN KEY (airline_name, flight_number, departure_dt)
        REFERENCES Flight(airline_name, flight_number, departure_dt)
);
 
# Airline Staff
CREATE TABLE Airline_Staff (
    username     VARCHAR(50)  PRIMARY KEY,
    airline_name VARCHAR(50)  NOT NULL,
    password     CHAR(32)     NOT NULL,
    first_name   VARCHAR(50)  NOT NULL,
    last_name    VARCHAR(50)  NOT NULL,
    date_of_birth DATE        NOT NULL,
    email        VARCHAR(100) NOT NULL,
    FOREIGN KEY (airline_name) REFERENCES Airline(airline_name)
);
 
# Staff Phone
CREATE TABLE Staff_Phone (
    username     VARCHAR(50) NOT NULL,
    phone_number VARCHAR(20) NOT NULL,
    PRIMARY KEY (username, phone_number),
    FOREIGN KEY (username) REFERENCES Airline_Staff(username)
);
 
# Rates
CREATE TABLE Rates (
    customer_email VARCHAR(100) NOT NULL,
    airline_name   VARCHAR(50)  NOT NULL,
    flight_number  VARCHAR(10)  NOT NULL,
    departure_dt   DATETIME     NOT NULL,
    rating         INT          NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment        VARCHAR(500),
    PRIMARY KEY (customer_email, airline_name, flight_number, departure_dt),
    FOREIGN KEY (customer_email) REFERENCES Customer(email),
    FOREIGN KEY (airline_name, flight_number, departure_dt)
        REFERENCES Flight(airline_name, flight_number, departure_dt)
);