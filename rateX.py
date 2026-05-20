import requests
from bs4 import BeautifulSoup
import time
import psycopg2 # import psycopg2 library
from datetime import datetime
from dotenv import load_dotenv
import os
import json

load_dotenv()
DB_LIST = json.loads(os.getenv('DB_LIST'))
cred_list = [json.loads(os.getenv(i)) for i in DB_LIST]


def currencty_to_refcurrency(rate,gbp):
    dollars=gbp*rate
    return dollars


def get_rate(databases):
    is_develop = False
    for i in databases:
        try:
            if is_develop:
                catalogdb = psycopg2.connect( # connect to PostgreSQL database
                    host="Localhost",
                    database="telusemdb", # use telusemdb as database name
                    user="pilot",
                    password="3343e&3592#17gG*"
                )
            else:
                print(f'is_develop={is_develop}')
                catalogdb = psycopg2.connect( # connect to PostgreSQL database
                    # host="168.119.239.240",
                    host="172.18.0.3",
                    database=i.get('database'), # use telusemdb as database name
                    user=i.get('user'),
                    password=i.get('password'),
                    options=f"-c search_path={i.get('schema')}"
                )
            cursor = catalogdb.cursor()
            cursor.execute("SELECT symbol,id FROM market_currency")
            res = cursor.fetchall()
            currency_list = [i[0] for i in res]
            currency_id = [i[1] for i in res]
            ref_currency = ['EUR','USD']
            ref_currency_id = [2,3]
            for j,ref_symbol in enumerate(ref_currency):
                for i,symbol in enumerate(currency_list):
                    ## from xe.com
                    try:
                        page = requests.get(f'https://www.xe.com/currencyconverter/convert/?Amount=1&From={symbol}&To={ref_symbol}')
                        soup = BeautifulSoup(page.text, 'html.parser')
                        tmp = soup.find(class_="sc-708e65be-1 chuBHG").text.split(' ')
                        finalamt = currencty_to_refcurrency(float(tmp[0]),float(1))

                        sql = "INSERT INTO market_converter (\"exchange_rate\", \"date\", \"currency_id\", \"reference_currency_id\", " \
                            "\"created_at\", \"created_by_id\", \"updated_at\", \"updated_by_id\") VALUES (%s, %s, %s, %s, %s, %s, %s, %s)" # use double quotes and %s placeholders
                        val = (finalamt, datetime.now(), currency_id[i], ref_currency_id[j], datetime.now(), 2, datetime.now(), 2)
                        cursor.execute(sql, val)
                        catalogdb.commit()
                        print(cursor.rowcount, "record inserted.")
                    except:
                        print('Fail to get')
                    time.sleep(5)
            cursor.close() # close cursor object
            catalogdb.close() # close connection object
        except Exception as e:
            print(f'Fail for database:{i.get("database")}')


if __name__ == '__main__':
    counter = 0
    # databases = [{'database':'telusemdb', 'user': 'telusem', 'password':'JsmHdb$hdf!kdlJlSbSIsj58JHsIDHlHVudLUJH0JH9HBIc0huj', 'schema':'telusem_schema'},
    #             {'database':'prosemdb', 'user': 'prosem', 'password':'xJyXfVhQiFs7EDSfR4noDSu3J2OBeVT3Y7otIm95LP3DSI5j3MSJB3o', 'schema':'prosem_schema'},
    #              {'database':'demodb', 'user': 'demo', 'password':'2Yp43ahVaAXhx3592#', 'schema':'prosem_schema'},
    #              {'database':'coradb', 'user': 'cora', 'password':'B0O1%h<R}{=2', 'schema':'cora_schema'},
    #              {'database':'pyramidseedsdb', 'user': 'pyramidseeds', 'password':'YTDysRTDfgHJB0ahVaAX^hx35O1(h<R}{=2345TGHJKLOkjhgF', 'schema':'pyramidseeds_schema'}]
    databases = [{'database':json.loads(os.getenv(i))['database'], 
                  'user':json.loads(os.getenv(i))['user'],
                  'password':json.loads(os.getenv(i))['password'],
                  'schema':json.loads(os.getenv(i))['schema']}
                    for i in DB_LIST]
    while(True):
        get_rate(databases)
        counter += 1
        print(counter)
        time.sleep(28800)
