import sqlite3
from flask import Flask, render_template, request, redirect, url_for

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
        # 表の作成を確定する
        conn.commit()
    # 途中でエラーが起きても、最後に必ずデータベースとの接続を閉じてファイルを安全に開放するための構文(try～finally:...close())
    finally:
        conn.close()

@app.route("/")
def index():
    return render_template("index.html", spots=[])

# /addにPOSTで届いたリクエストのみをregister()で処理する
@app.route("/add", methods=["POST"])
def register():
    # strip()で文字列の両端にある余白・改行を取り除く(or ""でNone.strip() でエラーになるのを防ぐ)
    name = (request.form.get("name") or "").strip()
    area = (request.form.get("area") or "").strip()
    genre = (request.form.get("category") or "").strip()
    memo = (request.form.get("memo") or "").strip()
    if not name:
        # nameが空だった場合、DB保存をスキップしてトップページへ戻す
        return redirect(url_for("index"))

    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        # INTOで表にデータを追加する
        cursor.execute(
            """
            INSERT INTO spots(name, area, genre, memo)
            VALUES(?, ?, ?, ?)
            """,
            (name, area, genre, memo),
        )
        # 表へデータの追加を確定する
        conn.commit()
    finally:
        conn.close()

    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
