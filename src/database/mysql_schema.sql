CREATE DATABASE IF NOT EXISTS stock_bot;
USE stock_bot;

CREATE TABLE IF NOT EXISTS stocks (
    symbol VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100),
    sector VARCHAR(50),
    priority INT DEFAULT 1
);

CREATE TABLE IF NOT EXISTS candles (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20),
    timestamp DATETIME,
    open DECIMAL(10,2), 
    high DECIMAL(10,2), 
    low DECIMAL(10,2), 
    close DECIMAL(10,2),
    volume BIGINT,
    INDEX idx_symbol_time (symbol, timestamp)
);

CREATE TABLE IF NOT EXISTS patterns (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50),
    talib_func VARCHAR(20),
    params JSON,
    success_rate DECIMAL(5,2),
    enabled BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS alerts (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20),
    pattern VARCHAR(50),
    confidence DECIMAL(5,2),
    price DECIMAL(10,2),
    volume_mult DECIMAL(5,2),
    timestamp DATETIME,
    alerted BOOLEAN DEFAULT FALSE
);
