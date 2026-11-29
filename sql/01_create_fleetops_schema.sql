USE fleetops_dw;

-- =====================================================
-- FLEETOPS DATA WAREHOUSE
-- MILESTONE 3: MYSQL RELATIONAL SCHEMA
-- Source: Validated Silver CSV datasets
-- Storage engine: InnoDB
-- =====================================================


-- 1. VEHICLES
CREATE TABLE vehicles (
    vehicle_id VARCHAR(20) NOT NULL,
    registration VARCHAR(20) NOT NULL,
    vehicle_type VARCHAR(50),
    make VARCHAR(50),
    model_year SMALLINT,
    home_depot VARCHAR(100),
    seats SMALLINT,
    fuel_type VARCHAR(30),
    status VARCHAR(30),

    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (vehicle_id),
    UNIQUE KEY uq_vehicles_lineage
        (source_file, source_row_number)
) ENGINE=InnoDB;


-- 2. DRIVERS
CREATE TABLE drivers (
    driver_id VARCHAR(20) NOT NULL,
    driver_name VARCHAR(100),
    home_depot VARCHAR(100),
    employment_type VARCHAR(40),
    licence_class VARCHAR(20),
    driver_status VARCHAR(30),

    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (driver_id),
    UNIQUE KEY uq_drivers_lineage
        (source_file, source_row_number)
) ENGINE=InnoDB;


-- 3. JOBS
CREATE TABLE jobs (
    job_id VARCHAR(20) NOT NULL,
    booking_id VARCHAR(20),
    customer_id VARCHAR(20),
    service_date DATE,
    service_type VARCHAR(60),
    depot VARCHAR(100),
    vehicle_id VARCHAR(20),
    driver_id VARCHAR(20),
    scheduled_start DATETIME,
    scheduled_end DATETIME,
    job_status VARCHAR(30),
    planned_distance_km DECIMAL(10,2),
    quoted_revenue_nzd DECIMAL(12,2),

    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (job_id),

    CONSTRAINT fk_jobs_vehicles
        FOREIGN KEY (vehicle_id)
        REFERENCES vehicles(vehicle_id),

    CONSTRAINT fk_jobs_drivers
        FOREIGN KEY (driver_id)
        REFERENCES drivers(driver_id),

    UNIQUE KEY uq_jobs_lineage
        (source_file, source_row_number)
) ENGINE=InnoDB;


-- 4. INVOICES
CREATE TABLE invoices (
    invoice_id VARCHAR(20) NOT NULL,
    job_id VARCHAR(20),
    booking_id VARCHAR(20),
    invoice_date DATE,
    customer_id VARCHAR(20),
    invoice_amount_nzd DECIMAL(12,2),
    invoice_status VARCHAR(30),

    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (invoice_id),

    CONSTRAINT fk_invoices_jobs
        FOREIGN KEY (job_id)
        REFERENCES jobs(job_id),

    UNIQUE KEY uq_invoices_lineage
        (source_file, source_row_number)
) ENGINE=InnoDB;


-- 5. QUOTES
CREATE TABLE quotes (
    booking_id VARCHAR(20) NOT NULL,
    customer_id VARCHAR(20),
    service_date DATE,
    service_type VARCHAR(60),
    depot VARCHAR(100),
    quoted_amount_nzd DECIMAL(12,2),
    quote_status VARCHAR(30),
    quote_date DATE,

    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (booking_id),

    UNIQUE KEY uq_quotes_lineage
        (source_file, source_row_number)
) ENGINE=InnoDB;


-- 6. MAINTENANCE WORK ORDERS
CREATE TABLE maintenance_work_orders (
    work_order_id VARCHAR(20) NOT NULL,
    vehicle_id VARCHAR(20),
    depot VARCHAR(100),
    opened_date DATE,
    closed_date DATE,
    maintenance_type VARCHAR(60),
    work_order_status VARCHAR(30),
    maintenance_cost_nzd DECIMAL(12,2),
    downtime_days INT,
    defect_flag VARCHAR(10),

    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (work_order_id),

    CONSTRAINT fk_maintenance_vehicles
        FOREIGN KEY (vehicle_id)
        REFERENCES vehicles(vehicle_id),

    UNIQUE KEY uq_maintenance_lineage
        (source_file, source_row_number)
) ENGINE=InnoDB;


-- 7. FUEL TRANSACTIONS
CREATE TABLE fuel_transactions (
    fuel_transaction_id VARCHAR(25) NOT NULL,
    vehicle_id VARCHAR(20),
    transaction_datetime DATETIME,
    depot VARCHAR(100),
    litres DECIMAL(10,2),
    price_per_litre_nzd DECIMAL(8,3),
    fuel_cost_nzd DECIMAL(12,2),
    odometer_km DECIMAL(12,2),

    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (fuel_transaction_id),

    CONSTRAINT fk_fuel_vehicles
        FOREIGN KEY (vehicle_id)
        REFERENCES vehicles(vehicle_id),

    UNIQUE KEY uq_fuel_lineage
        (source_file, source_row_number)
) ENGINE=InnoDB;


-- 8. VEHICLE TRIP ACTIVITY
CREATE TABLE vehicle_trip_activity (
    eroad_trip_id VARCHAR(25) NOT NULL,
    vehicle_id VARCHAR(20),
    trip_date DATE,
    start_time DATETIME,
    end_time DATETIME NULL,
    depot VARCHAR(100),
    linked_job_reference VARCHAR(20) NULL,
    distance_km DECIMAL(10,2),
    engine_hours DECIMAL(8,2),
    idle_minutes INT,
    trip_category VARCHAR(60),

    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (eroad_trip_id),

    CONSTRAINT fk_trips_vehicles
        FOREIGN KEY (vehicle_id)
        REFERENCES vehicles(vehicle_id),

    UNIQUE KEY uq_trips_lineage
        (source_file, source_row_number)
) ENGINE=InnoDB;


-- 9. FINANCE GENERAL LEDGER
CREATE TABLE finance_general_ledger (
    ledger_transaction_id VARCHAR(25) NOT NULL,
    transaction_date DATE,
    depot VARCHAR(100),
    cost_category VARCHAR(60),
    reference VARCHAR(50),
    amount_nzd DECIMAL(12,2),
    source_system VARCHAR(60),

    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (ledger_transaction_id),

    UNIQUE KEY uq_finance_lineage
        (source_file, source_row_number)
) ENGINE=InnoDB;


-- 10. INCIDENT REGISTER
CREATE TABLE incident_register (
    incident_id VARCHAR(20) NOT NULL,
    incident_date DATE,
    vehicle_id VARCHAR(20),
    depot VARCHAR(100),
    incident_category VARCHAR(60),
    severity VARCHAR(30),
    lost_time_flag VARCHAR(10),
    resolution_status VARCHAR(40),

    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (incident_id),

    UNIQUE KEY uq_incidents_lineage
        (source_file, source_row_number)
) ENGINE=InnoDB;


-- 11. MONTHLY OPERATING BUDGET
CREATE TABLE monthly_operating_budget (
    period_month DATE NOT NULL,
    depot VARCHAR(100) NOT NULL,
    cost_category VARCHAR(60) NOT NULL,
    budget_nzd DECIMAL(12,2),

    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (
        period_month,
        depot,
        cost_category
    ),

    UNIQUE KEY uq_budget_lineage
        (source_file, source_row_number)
) ENGINE=InnoDB;


-- =====================================================
-- END OF FLEETOPS RELATIONAL SCHEMA
-- =====================================================



SHOW TABLES;