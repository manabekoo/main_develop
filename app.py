import sqlite3
from flask import Flask, render_template

DB_PATH = "spots.db"

app = Flask(__name__)

def init_db():
    # 同じファイルにある"spots.db"(DBファイル)にアクセスする（ファイルがなければ自動で新規作成される）。
    conn = sqlite3.connect(DB_PATH)
    try:
        # SQL文をデータベースへ送信し、結果を受け取るための操作用オブジェクト(カーソル)を作成
        cursor = conn.cursor()
        # カッコ内の文をSQL文として実行する。（今回の場合、spotsと言う表が存在しなければ新しく生成され、その表内でid,name,area,genre,memoの列を用意する）
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS spots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                area TEXT,
                genre TEXT,
                memo TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
    # 途中でエラーが起きても、最後に必ずデータベースとの接続を閉じてファイルを安全に開放するための構文(try～finally:...close())
    finally:
        conn.close()

@app.route("/")
def index():
    return render_template("index.html", spots=[])


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
