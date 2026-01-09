/*
  # Employee Management Schema

  1. New Tables
    - `employees`
      - `id` (text, primary key) - Employee ID from biometric device
      - `name` (text) - Employee full name
      - `pay_rate` (numeric) - Hourly pay rate in IQD
      - `created_at` (timestamptz) - Record creation timestamp
      - `updated_at` (timestamptz) - Record last update timestamp
  
  2. Security
    - Enable RLS on `employees` table
    - Add policy for public access (local tool usage)
    
  Note: This is designed for a local business tool with simplified access policies
*/

CREATE TABLE IF NOT EXISTS employees (
  id text PRIMARY KEY,
  name text NOT NULL,
  pay_rate numeric DEFAULT 0,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

ALTER TABLE employees ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow public access to employees"
  ON employees
  FOR ALL
  USING (true)
  WITH CHECK (true);