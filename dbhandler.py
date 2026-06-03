import sqlite3
conobj=sqlite3.connect(database='bank.sqlite')
curobj=conobj.cursor()
query='''create table if not exists users(
acn integer primary key autoincrement,
fullname text,
pass text,
email text,
mob text,
adhar text,
bal float,
pan text,
dob datetime,
gender text,
acntype text,
opnbal float,
addr text,
country text,
opendate text
)
'''
curobj.execute(query)
conobj.close()
print('table managed')