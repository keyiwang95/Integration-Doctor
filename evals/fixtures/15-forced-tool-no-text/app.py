"""Summarise the newest ticket and print a dashboard row."""

from client import summarise
from formatter import to_dashboard_row

if __name__ == "__main__":
    ticket = "Customers in the EU region cannot download invoices since 09:00 UTC."
    print(to_dashboard_row(summarise(ticket)))
