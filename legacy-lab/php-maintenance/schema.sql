CREATE TABLE customers (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  customer_type TEXT NOT NULL DEFAULT 'standard'
);

CREATE TABLE work_orders (
  id INTEGER PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  customer_id INTEGER NOT NULL REFERENCES customers(id),
  is_rush INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'open'
);

CREATE TABLE work_order_items (
  id INTEGER PRIMARY KEY,
  work_order_id INTEGER NOT NULL REFERENCES work_orders(id),
  type TEXT NOT NULL,           -- 'labour' | 'part'
  description TEXT NOT NULL,
  qty TEXT NOT NULL,            -- stored as text since 2014
  unit_price TEXT NOT NULL
);

INSERT INTO customers VALUES (1, 'Penang Wafer Fab', 'contract'), (2, 'Bayan Lepas Tooling', 'standard');
INSERT INTO work_orders VALUES (1041, 'WO-1041', 2, 0, 'closed'), (1042, 'WO-1042', 1, 0, 'closed'), (1043, 'WO-1043', 1, 1, 'open');
INSERT INTO work_order_items (work_order_id, type, description, qty, unit_price) VALUES
  (1041, 'labour', 'Spindle inspection', '2', '150.00'),
  (1041, 'part',   'Bearing 6204',       '4', '35.50'),
  (1042, 'labour', 'Chiller service',    '3', '150.00'),
  (1042, 'part',   'Coolant filter',     '2', '80.00'),
  (1043, 'labour', 'Emergency pump repair', '1.5', '180.00');
