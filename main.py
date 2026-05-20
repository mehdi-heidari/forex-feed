import requests
from bs4 import BeautifulSoup
import time
import mysql.connector
from datetime import datetime


def currencty_to_refcurrency(rate,gbp):
    dollars=gbp*rate
    return dollars


def get_rate():
    is_develop = False
    if is_develop:
        catalogdb = mysql.connector.connect(
            host="Localhost",
            user="pilot",
            password="3343e&3592#17gG*",
            port="3366",
            database="catalogdb"
        )
    else:
        catalogdb = mysql.connector.connect(
            host="168.119.239.240",
            user="pilot",
            password="3343e&3592#17gG*",
            port="3366",
            database="catalogdb"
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
            page = requests.get(f'https://www.xe.com/currencyconverter/convert/?Amount=1&From={symbol}&To={ref_symbol}')
            soup = BeautifulSoup(page.text, 'html.parser')
            tmp = soup.find(class_="result__BigRate-sc-1bsijpp-1 iGrAod").text.split(' ')
            finalamt = currencty_to_refcurrency(float(tmp[0]),float(1))

            sql = "INSERT INTO market_converter (exchange_rate, date, currency_id, reference_currency_id, " \
                  "created_at, created_by_id, updated_at, updated_by_id) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
            val = (finalamt, datetime.now(), currency_id[i], ref_currency_id[j], datetime.now(), 2, datetime.now(), 2)
            cursor.execute(sql, val)
            catalogdb.commit()
            print(cursor.rowcount, "record inserted.")
            time.sleep(30)
    cursor.close()
    del catalogdb


if __name__ == '__main__':
    counter = 0
    while(True):
        get_rate()
        counter += 1
        print(counter)
        time.sleep(28800)


