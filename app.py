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
    conn = sqlite3.connect(DB_PATH)
    # 取得した1行データを、番号（タプル）ではなく『列名（辞書っぽいキー）』で取り出せるようにする設定
    conn.row_factory = sqlite3.Row
    name = (request.args.get("name") or "").strip()
    area = (request.args.get("area") or "").strip()
    genre = (request.args.get("genre") or "").strip()
    # 最終的に DB に渡す「命令文」
    sql = "SELECT * FROM spots"
    # WHERE の後ろにつなぐ「条件の部品」
    conditions = []
    # 条件の中の ? にあとからはめる「実際の検索語」
    params = []
    if name:
        # ?は完全一致、LIKE ?は部分一致、%は前後に何文字か異なる文字があっても良いと言う意味
        conditions.append("name LIKE ?")
        params.append(f"%{name}%")
    if area:
        conditions.append("area LIKE ?")
        params.append(f"%{area}%")
    if genre:
        conditions.append("genre = ?")
        params.append(genre)

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY id DESC"

    try:
        cursor = conn.cursor()
        # spots表から表示用の列を取得する
        cursor.execute(sql, params)
        # fetchall()で取得した結果を全て取り出す
        spots = cursor.fetchall()
        if app.debug:
         app.logger.debug("spots count=%d rows=%s", len(spots), [dict(row) for row in spots])
    finally:
        conn.close()

    # templates/index.html の型紙に、spots（DB から取ってきたデータ）を流し込んで、ブラウザに返す HTML を完成させる処理
    return render_template(
        "index.html",
        spots=spots,
        name=name,
        area=area,
        genre=genre,
    )

# /add(宛先)にPOST(と言う送信方法)で届いたリクエストのみをregister()で処理する
@app.route("/add", methods=["POST"])
def register():
    # strip()で文字列の両端にある余白・改行を取り除く(or ""でNone.strip() でエラーになるのを防ぐ)
    name = (request.form.get("name") or "").strip()
    area = (request.form.get("area") or "").strip()
    genre = (request.form.get("genre") or "").strip()
    memo = (request.form.get("memo") or "").strip()
    if not name:
        # nameが空だった場合、DB保存をスキップしてトップページへ戻す(2重送信防止)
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
