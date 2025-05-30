-- Recommended Fix: Alter the column to use FLOAT
ALTER TABLE invoices
MODIFY amount FLOAT;