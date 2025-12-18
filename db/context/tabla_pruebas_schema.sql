-- tabla_pruebas schema
-- This table holds raw customer/phone data imported from external sources
-- Created via /raw/upload endpoint

create table if not exists public.tabla_pruebas (
   "Country"              text null,
   "Account"              int8 null,
   "Name"                 text null,
   "First Name"           text null,
   "Customer Type"        text null,
   "APP_DT"               timestamp null,
   "Ultima Compra"        timestamp null,
   "Fax"                  float8 null,
   "Home"                 float8 null,
   "Mobile"               float8 null,
   "Office"               float8 null,
   "Other"                float8 null,
   "Count"                int8 null,
   "Cuenta dígitos"       int8 null,
   "Campo Mobile"         float8 null,
   "Nombre"               text null,
   "Campo Home"           float8 null,
   "Mobile para Whatsapp" int8 null
);

-- Index for faster lookups by Account
create index if not exists idx_tabla_pruebas_account on
   public.tabla_pruebas (
      "Account"
   );
create index if not exists idx_tabla_pruebas_country on
   public.tabla_pruebas (
      "Country"
   );