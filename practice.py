#!/usr/bin/env python3
"""SQL practice — INNER JOIN + core SQL.  (SQLite, no install needed.)

Run:  python3 practice.py

Three questions build on a users / blogs / comments schema.
Write your query, drop it into check(n, "SELECT ..."), and it tells you
whether your result matches the expected answer.
"""
import sqlite3

SCHEMA_AND_SEED = """
DROP TABLE IF EXISTS comments;
DROP TABLE IF EXISTS blogs;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id      INTEGER PRIMARY KEY,
    name    TEXT NOT NULL,
    country TEXT NOT NULL
);

CREATE TABLE blogs (
    id         INTEGER PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id),
    title      TEXT NOT NULL,
    category   TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE comments (
    id         INTEGER PRIMARY KEY,
    blog_id    INTEGER NOT NULL REFERENCES blogs(id),
    user_id    INTEGER NOT NULL REFERENCES users(id),
    body       TEXT NOT NULL,
    created_at TEXT NOT NULL
);

INSERT INTO users (id, name, country) VALUES
    (1, 'Amina',   'KE'),
    (2, 'Brian',   'KE'),
    (3, 'Cynthia', 'UG'),
    (4, 'Dennis',  'TZ'),
    (5, 'Esther',  'KE');

INSERT INTO blogs (id, user_id, title, category, created_at) VALUES
    (1,  1, 'Amina on tech',      'tech',    '2026-07-01'),
    (2,  1, 'Amina on food',      'food',    '2026-07-02'),
    (3,  1, 'Amina on travel',    'travel',  '2026-07-03'),
    (4,  1, 'Amina on finance',   'finance', '2026-07-04'),
    (5,  2, 'Brian on tech',      'tech',    '2026-07-01'),
    (6,  2, 'Brian on tech 2',    'tech',    '2026-07-02'),
    (7,  2, 'Brian on food',      'food',    '2026-07-03'),
    (8,  3, 'Cynthia on travel',  'travel',  '2026-07-01'),
    (9,  3, 'Cynthia on food',    'food',    '2026-07-02'),
    (10, 3, 'Cynthia on finance', 'finance', '2026-07-03'),
    (11, 4, 'Dennis on tech',     'tech',    '2026-07-01');

INSERT INTO comments (blog_id, user_id, body, created_at) VALUES
    (1, 2, 'nice',    '2026-07-05'),
    (1, 3, 'agree',   '2026-07-05'),
    (1, 1, 'thanks!', '2026-07-05'),
    (1, 4, 'good',    '2026-07-06'),
    (1, 5, 'love it', '2026-07-06'),
    (1, 2, 'again',   '2026-07-07'),

    (5, 1, 'solid',   '2026-07-05'),
    (5, 3, 'cool',    '2026-07-05'),
    (5, 4, 'nice',    '2026-07-06'),
    (5, 5, 'hmm',     '2026-07-06'),
    (5, 1, 'more?',   '2026-07-07'),

    (8, 1, 'great',   '2026-07-05'),
    (8, 2, 'fun',     '2026-07-05'),
    (8, 5, 'wow',     '2026-07-06'),

    (11, 4, 'my take', '2026-07-05'),
    (11, 1, 'ok',      '2026-07-06');
"""

QUESTIONS = """
================================ QUESTIONS ================================

Schema:
  users(id, name, country)
  blogs(id, user_id, title, category, created_at)
  comments(id, blog_id, user_id, body, created_at)

Rules: use INNER JOIN (plain JOIN is fine).
No LEFT/RIGHT/OUTER joins needed.

------------------------------------------------------------------
Q1  [medium]  Diverse writers
Return the name of every user who has published blogs in MORE THAN TWO
distinct categories, along with how many distinct categories that is.
Order by the category count, highest first.

------------------------------------------------------------------
Q2  [medium-hard]  Popular posts
For every blog that has received AT LEAST 5 comments, return the blog
title, the author's name, and the number of comments.
Highest comment count first.

------------------------------------------------------------------
Q3  [hard]  Talking to yourself
Return the names of users who have commented on their OWN blog.
==================================================================
"""

EXPECTED = {
    1: [("Amina", 4), ("Cynthia", 3)],
    2: [("Amina on tech", "Amina", 6), ("Brian on tech", "Brian", 5)],
    3: [("Amina",), ("Dennis",)],
}

_conn = sqlite3.connect(":memory:")
_conn.executescript(SCHEMA_AND_SEED)


def check(n, sql):
    try:
        got = _conn.execute(sql).fetchall()
    except sqlite3.Error as e:
        print(f"Q{n}: SQL error -> {e}")
        return

    exp = EXPECTED[n]
    ok = (got == exp) if n != 3 else (sorted(got) == sorted(exp))

    print(f"Q{n}: {'PASS ✅' if ok else 'not yet ❌'}")

    if not ok:
        print("Returned:", got)
        print("Expected:", exp)


if __name__ == "__main__":
    print(QUESTIONS)

    check(1, """
    SELECT
        users.name,
        COUNT(DISTINCT blogs.category) AS category_count
    FROM users
    JOIN blogs
        ON users.id = blogs.user_id
    GROUP BY users.id, users.name
    HAVING COUNT(DISTINCT blogs.category) > 2
    ORDER BY category_count DESC;
    """)

    check(2, """
    SELECT
        blogs.title,
        users.name,
        COUNT(comments.id) AS comment_count
    FROM blogs
    JOIN users
        ON blogs.user_id = users.id
    JOIN comments
        ON blogs.id = comments.blog_id
    GROUP BY blogs.id, blogs.title, users.name
    HAVING COUNT(comments.id) >= 5
    ORDER BY comment_count DESC;
    """)

    check(3, """
    SELECT DISTINCT
        users.name
    FROM users
    JOIN blogs
        ON users.id = blogs.user_id
    JOIN comments
        ON blogs.id = comments.blog_id
       AND blogs.user_id = comments.user_id;
    """)