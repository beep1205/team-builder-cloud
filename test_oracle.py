import oracledb

# enable thick mode
oracledb.init_oracle_client(lib_dir=r"C:\Users\bhara\Downloads\instantclient-basic-windows.x64-23.26.0.0.0\instantclient_23_0")

con = oracledb.connect(
    user="FOOTBALL",
    password="football123",
    dsn="localhost:1521/xe"
)
print("Connected!")
