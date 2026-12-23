import mysql.connector
import streamlit as st

def get_connection():

    con = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root@123",
        database="AIPA Attendance"
    )

    return con