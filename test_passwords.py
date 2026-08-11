import psycopg

passwords = ['postgres', '1234', '123456', 'admin', 'root', 'sagib2026', '12345']

for p in passwords:
    try:
        conn = psycopg.connect(f'postgresql://postgres:{p}@localhost:5432/postgres', autocommit=True)
        print(f'ЗНАЙШЛИ ПРАВИЛЬНИЙ ПАРОЛЬ: {p}')
        conn.close()
        break
    except Exception:
        pass
