<?php
// Legacy configuration file (2014). Global array, included everywhere.
$CONFIG = array(
    'app_name'                 => 'PlantCare Maintenance',
    'db_path'                  => __DIR__ . '/data/maintenance.db',
    'vat_rate'                 => 0.11,
    'contract_labour_discount' => 0.10,   // contract customers: 10% off labour only
    'rush_surcharge'           => 0.25,   // rush jobs: +25% on labour
    'currency'                 => 'MYR',
);
