-- Fictional snapshot produced with the v0.2.0 repository; never personal data.
BEGIN TRANSACTION;
CREATE TABLE measurements (
                    id TEXT PRIMARY KEY NOT NULL,
                    measured_at TEXT NOT NULL,
                    kind TEXT NOT NULL CHECK(kind IN ('pressao','peso','glicemia')),
                    systolic INTEGER, diastolic INTEGER, pulse INTEGER,
                    weight TEXT, glucose INTEGER, context TEXT,
                    note TEXT NOT NULL DEFAULT '' CHECK(length(note) <= 5000),
                    CHECK (
                        (kind='pressao' AND systolic IS NOT NULL AND diastolic IS NOT NULL AND pulse IS NOT NULL
                         AND typeof(systolic)='integer' AND systolic BETWEEN 1 AND 400
                         AND typeof(diastolic)='integer' AND diastolic BETWEEN 1 AND 300
                         AND typeof(pulse)='integer' AND pulse BETWEEN 1 AND 350
                         AND weight IS NULL AND glucose IS NULL AND context IS NULL)
                        OR (kind='peso' AND weight IS NOT NULL AND CAST(weight AS REAL)>0
                            AND CAST(weight AS REAL)<=700 AND systolic IS NULL AND diastolic IS NULL
                            AND pulse IS NULL AND glucose IS NULL AND context IS NULL)
                        OR (kind='glicemia' AND glucose IS NOT NULL AND typeof(glucose)='integer'
                            AND glucose BETWEEN 1 AND 2000 AND context IS NOT NULL
                            AND context IN ('jejum','antes_refeicao','apos_refeicao','outro')
                            AND systolic IS NULL AND diastolic IS NULL AND pulse IS NULL AND weight IS NULL)
                    )
                );
INSERT INTO "measurements" VALUES('00000000-0000-4000-8000-000000000001','2026-09-15T20:27','pressao',144,89,82,NULL,NULL,NULL,'FICTÍCIO: ação, "aspas"
segunda linha');
INSERT INTO "measurements" VALUES('00000000-0000-4000-8000-000000000002','2026-09-15T20:27','peso',NULL,NULL,NULL,'70.125',NULL,NULL,'FICTÍCIO: ação, "aspas"
segunda linha');
INSERT INTO "measurements" VALUES('00000000-0000-4000-8000-000000000003','2026-09-15T20:27','glicemia',NULL,NULL,NULL,NULL,96,'jejum','FICTÍCIO: ação, "aspas"
segunda linha');
CREATE INDEX measurements_date ON measurements(measured_at);
COMMIT;
PRAGMA user_version = 2;
