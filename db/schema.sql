create table if not exists phone_records (
   id                serial primary key,
   country           varchar(5),
   account           varchar(100),
   name              varchar(200),
   first_name        varchar(200),
   customer_type     varchar(100),
   app_dt            timestamp,
   ultima_compra     timestamp,
   fax               varchar(50),
   home              varchar(50),
   mobile            varchar(50),
   office            varchar(50),
   other             varchar(50),
   count             integer,
   cuenta_digitos    integer,
   campo_mobile      varchar(50),
   nombre_field      varchar(200),
   campo_home        varchar(50),
   mobile_whatsapp   varchar(50),

    -- Standard normalized fields used by validator
   original_number   varchar(50),
   normalized_number varchar(50),
   type              varchar(20),
   is_valid          boolean,
   reason            text,
   created_at        timestamp default now()
);

create index if not exists idx_phone_country on
   phone_records (
      country
   );
create index if not exists idx_phone_valid on
   phone_records (
      is_valid
   );
create index if not exists idx_phone_number on
   phone_records (
      normalized_number
   );