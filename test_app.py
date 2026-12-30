import sqlite3

import app


def fresh():
    db = sqlite3.connect(":memory:", isolation_level=None)
    app.setup(db)
    return db


def test_freed_seats_go_to_the_waitlist():
    db = fresh()
    app.join(db, "Ana", 2)
    app.cancel(db, 2)
    assert app.observe(db)["offered a table"] == ["Ana (party of 2)"]
    assert app.observe(db)["free seats"] == 0


def test_never_overbooks():
    db = fresh()
    app.join(db, "Ana", 2)
    app.cancel(db, 1)
    assert app.observe(db)["offered a table"] == []
    assert app.observe(db)["free seats"] == 1
