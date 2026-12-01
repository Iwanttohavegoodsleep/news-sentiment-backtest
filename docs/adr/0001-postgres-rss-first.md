# 0001 Start with Postgres and RSS

We need a record of which headlines we saw and when we saw them. Postgres gives
us a unique URL constraint and timezone-aware timestamps. Alembic records the
schema so a local database can be recreated as it changes.

RSS gives us headlines, links, and publication dates from publishers without
needing developer accounts for Reddit or X. A feed usually covers only recent
stories, so we'll have to collect data over time. Some feeds omit publication
dates, and publishers can publish the same story under different URLs.

Postgres adds a service to the local setup. The tests use SQLite so they can
run without that service or an internet connection.
