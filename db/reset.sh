#!/bin/bash

DB_HOST=127.0.0.1
DB_PORT=3301
DB_USERID=scion
DB_USERPW=scion1234
DB_SCHEMA=scion

DEFAULT_DIR=./


# create tables
mysql -h$DB_HOST -P$DB_PORT -u$DB_USERID -p$DB_USERPW $DB_SCHEMA < $DEFAULT_DIR/ai_vhno_create.sql

# init data
# mysql -h$DB_HOST -P$DB_PORT -u$DB_USERID -p$DB_USERPW $DB_SCHEMA < $DEFAULT_DIR/ai_vhno_init.sql
