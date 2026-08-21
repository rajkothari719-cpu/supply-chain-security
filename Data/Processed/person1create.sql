USE supply_chain_security_db;

CREATE TABLE IF NOT EXISTS adversarial_evolution_logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    generation_number INT NOT NULL,
    best_fitness_score DECIMAL(6,4) NOT NULL,
    average_fitness_score DECIMAL(6,4) NOT NULL,
    best_chromosome VARCHAR(255) NOT NULL,
    simulated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
