-- Run these in a PostgreSQL instance after schema and sample data are loaded.
SELECT count(*) AS table_count FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE';
SELECT table_name, count(*) AS columns FROM information_schema.columns WHERE table_schema='public' GROUP BY table_name ORDER BY table_name;
SELECT indexname, tablename FROM pg_indexes WHERE schemaname='public' ORDER BY tablename,indexname;
-- Requires actual rows in AccountMember to measure runtime:
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM "AccountMember" WHERE "CustomerID"=1001 ORDER BY "StartDate" DESC;
-- NOTE: 0-row results do not demonstrate index performance; compare real test data.
