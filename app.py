import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer

# Database create
conn = sqlite3.connect('coffee.db')
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS coffees
             (id INTEGER PRIMARY KEY, name TEXT, votes INTEGER)''')
c.execute("SELECT count(*) FROM coffees")
if c.fetchone()[0] == 0:
    c.executemany("INSERT INTO coffees (name, votes) VALUES (?, ?)",
                  [('Filter Coffee', 0), ('Cappuccino', 0), ('Cold Coffee', 0), ('Espresso', 0)])
conn.commit()
conn.close()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        conn = sqlite3.connect('coffee.db')
        c = conn.cursor()
        if self.path.startswith('/vote/'):
            id = self.path.split('/')[-1]
            c.execute("UPDATE coffees SET votes = votes + 1 WHERE id = ?", (id,))
            conn.commit()
            self.send_response(302)
            self.send_header('Location', '/')
            self.end_headers()
            return
        
        c.execute("SELECT * FROM coffees")
        coffees = c.fetchall()
        conn.close()

        html = "<h1>☕ Coffee Rating App</h1>"
        for coffee in coffees:
            html += f"<p>{coffee[1]} - Votes: {coffee[2]} <a href='/vote/{coffee[0]}'><button>Vote 👍</button></a></p>"
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())

print("Running on http://localhost:8000")
HTTPServer(('localhost', 8000), Handler).serve_forever()