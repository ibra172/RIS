from datetime import date

def first():
    date1 = date.today()
    print(date1)
    date2 = date(2026, 11, 5)
    print(date2)
    year = date2.year
    print(year)
    return True

if __name__ == '__main__':
    first()