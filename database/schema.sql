CREATE TABLE IF NOT EXISTS gigs (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    seller_id BIGINT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(255),
    price DECIMAL(10,2) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_gigs_category ON gigs (category);
CREATE INDEX IF NOT EXISTS idx_gigs_seller_id ON gigs (seller_id);

INSERT INTO gigs (seller_id, title, description, category, price)
VALUES
    (1, 'Logo Design Package', 'Create a clean and modern logo for your startup.', 'Design', 250.00),
    (2, 'WordPress Setup', 'Set up and customize a business website on WordPress.', 'Web Development', 500.00),
    (3, 'Social Media Content Plan', 'Build a monthly content calendar and campaign ideas.', 'Marketing', 180.00)
ON DUPLICATE KEY UPDATE title = VALUES(title), description = VALUES(description), category = VALUES(category), price = VALUES(price);
