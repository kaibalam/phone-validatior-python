# Database Context Files

This folder contains SQL schema definitions for raw data tables used by the Phone Validator project.

## Files

- `tabla_pruebas_schema.sql` - Schema definition for the `tabla_pruebas` table, which stores raw customer/phone data imported from external sources.

## Usage

These schemas can be used to document existing tables or to create new tables for staging raw data before ETL processing.

Execute a schema file in your database:

```bash
psql -U postgres -d validator_db -f tabla_pruebas_schema.sql
```

## Table: tabla_pruebas

Columns:

- Country: Customer country (text)
- Account: Account number (integer)
- Name: Customer name (text)
- First Name: Customer first name (text)
- Customer Type: Type of customer (text)
- APP_DT: Application date (timestamp)
- Ultima Compra: Last purchase date (timestamp)
- Fax: Fax number (float)
- Home: Home phone number (float)
- Mobile: Mobile phone number (float)
- Office: Office phone number (float)
- Other: Other contact number (float)
- Count: Record count (integer)
- Cuenta dígitos: Digit count (integer)
- Campo Mobile: Mobile field value (float)
- Nombre: Name field (text)
- Campo Home: Home field value (float)
- Mobile para Whatsapp: WhatsApp mobile number (integer)
