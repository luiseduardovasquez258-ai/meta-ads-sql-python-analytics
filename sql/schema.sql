DROP TABLE IF EXISTS ad_performance;

CREATE TABLE ad_performance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_date TEXT NOT NULL,
    report_month TEXT NOT NULL,
    campaign_name TEXT NOT NULL,
    objective TEXT NOT NULL,
    placement TEXT NOT NULL,
    impressions INTEGER NOT NULL CHECK (impressions > 0),
    clicks INTEGER NOT NULL CHECK (clicks >= 0 AND clicks <= impressions),
    spend REAL NOT NULL CHECK (spend >= 0),
    conversions INTEGER NOT NULL CHECK (conversions >= 0),
    revenue REAL NOT NULL CHECK (revenue >= 0),
    UNIQUE (report_date, campaign_name, objective, placement)
);

CREATE INDEX idx_ad_performance_month ON ad_performance (report_month);
CREATE INDEX idx_ad_performance_objective ON ad_performance (objective);
CREATE INDEX idx_ad_performance_placement ON ad_performance (placement);
