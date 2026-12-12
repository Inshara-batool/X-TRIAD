
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    website TEXT,
    location TEXT,
    description TEXT,
    source_url TEXT NOT NULL UNIQUE,
    industry TEXT,
    services TEXT NOT NULL DEFAULT '[]',
    niche_relevance TEXT NOT NULL
        CHECK (niche_relevance IN ('high', 'medium', 'low')),
    relevance_reason TEXT NOT NULL,
    evidence TEXT NOT NULL DEFAULT '[]',
    lead_potential TEXT NOT NULL
        CHECK (lead_potential IN ('high', 'medium', 'low')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS research_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_request TEXT NOT NULL,
    industry TEXT,
    business_type TEXT,
    location TEXT,
    keywords TEXT NOT NULL DEFAULT '[]',
    max_results INTEGER NOT NULL DEFAULT 5,
    status TEXT NOT NULL
        CHECK (status IN ('completed', 'partial', 'failed')),
    total_candidates INTEGER NOT NULL DEFAULT 0,
    successful_research INTEGER NOT NULL DEFAULT 0,
    failed_research INTEGER NOT NULL DEFAULT 0,
    results_summary TEXT NOT NULL DEFAULT '[]',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

