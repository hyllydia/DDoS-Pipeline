"""
1.python connect db and create table 6700_influx
2.Get data and save in 6700_influx
3.grafana get data from 10.7.13.201/influxdb
"""


from influxdb import InfluxDBClient

try:
    client = InfluxDBClient('10.7.13.201', 8086, timeout=10)
    database_list = client.get_list_database()
except Exception as e:
    print("connect InfluxDB failed", e)
def drop_measurement():
    client.switch_database("sonicwall")
    client.drop_measurement("6700_ASAN_memory")

def save_to_influxdb(value1,value2,value3,value4):
    client.switch_database("sonicwall")
    json_body = [
        {
            "measurement": "6700_ASAN_memory",
            "tags": {
                    "db1": "Total",
                    "db2": "Free",
                    "db3": "Available",
                    "db4": "All Available"
            },
            # "time": "2018-05-16T21:58:00Z",
            "fields": {
                    "Total system memory": value1,
                    "Free system memory": value2,
                    "Available system memory": value3,
                    "All Available memory": value4
        }

        }
    ]
    client.write_points(json_body)
    print("save data to influxdb success!")


