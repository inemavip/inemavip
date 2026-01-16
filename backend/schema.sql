-- Telegram AI Memory System - Database Schema
-- 3-Layer Evolutionary Semantic Memory

-- ===========================================
-- LAYER 1: HISTORICAL ARCHIVE (Immutable)
-- ===========================================

CREATE TABLE IF NOT EXISTS messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    message_id BIGINT NOT NULL,
    chat_id BIGINT NOT NULL,
    group_name VARCHAR(500),
    subgroup_name VARCHAR(500),
    timestamp TIMESTAMPTZ NOT NULL,
    author VARCHAR(255),
    author_id BIGINT,
    content_type VARCHAR(50) NOT NULL CHECK (content_type IN ('text', 'youtube', 'pdf', 'audio', 'image', 'link')),
    raw_content TEXT,
    processed_content TEXT,
    html_content TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(chat_id, message_id)
);

CREATE INDEX idx_messages_timestamp ON messages(timestamp DESC);
CREATE INDEX idx_messages_chat ON messages(chat_id, timestamp DESC);
CREATE INDEX idx_messages_author ON messages(author_id);
CREATE INDEX idx_messages_type ON messages(content_type);
CREATE INDEX idx_messages_metadata ON messages USING GIN (metadata);

COMMENT ON TABLE messages IS 'Layer 1: Immutable historical archive of all messages';
COMMENT ON COLUMN messages.raw_content IS 'Original unprocessed content';
COMMENT ON COLUMN messages.processed_content IS 'Cleaned markdown content';

-- ===========================================
-- LAYER 2: CURRENT KNOWLEDGE STATE
-- ===========================================

CREATE TYPE confidence_level AS ENUM ('very_low', 'low', 'medium', 'high', 'very_high');

CREATE TABLE IF NOT EXISTS knowledge_current (
    concept_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    concept_name VARCHAR(500) NOT NULL,
    category VARCHAR(255) NOT NULL,
    current_understanding TEXT NOT NULL,
    confidence_score FLOAT CHECK (confidence_score >= 0 AND confidence_score <= 1),
    confidence_level confidence_level,
    last_updated TIMESTAMPTZ DEFAULT NOW(),
    sources JSONB DEFAULT '[]',  -- Array of message IDs that support this
    related_concepts JSONB DEFAULT '[]',  -- Related concept IDs
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_knowledge_category ON knowledge_current(category);
CREATE INDEX idx_knowledge_updated ON knowledge_current(last_updated DESC);
CREATE INDEX idx_knowledge_confidence ON knowledge_current(confidence_score DESC);
CREATE INDEX idx_knowledge_name ON knowledge_current(concept_name);
CREATE INDEX idx_knowledge_sources ON knowledge_current USING GIN (sources);

COMMENT ON TABLE knowledge_current IS 'Layer 2: Current state of community knowledge';
COMMENT ON COLUMN knowledge_current.current_understanding IS 'Current truth/belief of the community';
COMMENT ON COLUMN knowledge_current.sources IS 'Message IDs that support this understanding';

-- ===========================================
-- LAYER 3: EVOLUTIONARY TIMELINE
-- ===========================================

CREATE TYPE evolution_event AS ENUM ('created', 'updated', 'corrected', 'complemented', 'contradicted', 'resolved', 'historical');

CREATE TABLE IF NOT EXISTS knowledge_evolution (
    evolution_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    concept_id UUID REFERENCES knowledge_current(concept_id) ON DELETE CASCADE,
    timestamp TIMESTAMPTZ NOT NULL,
    event_type evolution_event NOT NULL,
    previous_state TEXT,
    new_state TEXT NOT NULL,
    reason TEXT,
    confidence_delta FLOAT,  -- Change in confidence
    source_message_id UUID REFERENCES messages(id),
    processed_by VARCHAR(100) DEFAULT 'o1-mini',  -- Which model made the decision
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_evolution_concept ON knowledge_evolution(concept_id, timestamp DESC);
CREATE INDEX idx_evolution_timestamp ON knowledge_evolution(timestamp DESC);
CREATE INDEX idx_evolution_event ON knowledge_evolution(event_type);
CREATE INDEX idx_evolution_source ON knowledge_evolution(source_message_id);

COMMENT ON TABLE knowledge_evolution IS 'Layer 3: Timeline of how knowledge evolved';
COMMENT ON COLUMN knowledge_evolution.previous_state IS 'What was believed before';
COMMENT ON COLUMN knowledge_evolution.new_state IS 'What is believed now';
COMMENT ON COLUMN knowledge_evolution.reason IS 'Why the change happened';

-- ===========================================
-- DEBATES & CONTRADICTIONS
-- ===========================================

CREATE TABLE IF NOT EXISTS debates (
    debate_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    concept_id UUID REFERENCES knowledge_current(concept_id),
    question TEXT NOT NULL,
    positions JSONB NOT NULL,  -- Array of different positions
    sources JSONB DEFAULT '[]',  -- Messages supporting each position
    resolved BOOLEAN DEFAULT FALSE,
    resolution TEXT,
    resolved_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_debates_concept ON debates(concept_id);
CREATE INDEX idx_debates_resolved ON debates(resolved);
CREATE INDEX idx_debates_updated ON debates(updated_at DESC);

COMMENT ON TABLE debates IS 'Active debates and contradictions in understanding';

-- ===========================================
-- YOUTUBE VIDEOS
-- ===========================================

CREATE TABLE IF NOT EXISTS youtube_videos (
    video_id VARCHAR(20) PRIMARY KEY,
    url VARCHAR(500) NOT NULL,
    title VARCHAR(500),
    description TEXT,
    duration INTEGER,  -- seconds
    transcript TEXT,
    has_transcript BOOLEAN DEFAULT FALSE,
    language VARCHAR(10),
    message_id UUID REFERENCES messages(id),
    metadata JSONB DEFAULT '{}',
    processed_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_youtube_message ON youtube_videos(message_id);
CREATE INDEX idx_youtube_transcript ON youtube_videos(has_transcript);

COMMENT ON TABLE youtube_videos IS 'YouTube videos shared in groups with transcripts';

-- ===========================================
-- CHECKPOINTS (for incremental sync)
-- ===========================================

CREATE TABLE IF NOT EXISTS sync_checkpoints (
    chat_id BIGINT PRIMARY KEY,
    chat_name VARCHAR(500),
    last_message_id BIGINT NOT NULL,
    last_sync_at TIMESTAMPTZ DEFAULT NOW(),
    total_messages INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE
);

COMMENT ON TABLE sync_checkpoints IS 'Track last synced message per chat for incremental updates';

-- ===========================================
-- VIEWS FOR COMMON QUERIES
-- ===========================================

-- View: Latest knowledge state with evolution count
CREATE OR REPLACE VIEW v_knowledge_summary AS
SELECT 
    kc.concept_id,
    kc.concept_name,
    kc.category,
    kc.current_understanding,
    kc.confidence_score,
    kc.last_updated,
    COUNT(DISTINCT ke.evolution_id) as evolution_count,
    jsonb_array_length(kc.sources) as source_count
FROM knowledge_current kc
LEFT JOIN knowledge_evolution ke ON kc.concept_id = ke.concept_id
GROUP BY kc.concept_id, kc.concept_name, kc.category, kc.current_understanding, 
         kc.confidence_score, kc.last_updated, kc.sources;

-- View: Active debates
CREATE OR REPLACE VIEW v_active_debates AS
SELECT 
    d.debate_id,
    d.question,
    kc.concept_name,
    kc.category,
    d.positions,
    d.created_at,
    d.updated_at
FROM debates d
JOIN knowledge_current kc ON d.concept_id = kc.concept_id
WHERE d.resolved = FALSE
ORDER BY d.updated_at DESC;

-- ===========================================
-- FUNCTIONS
-- ===========================================

-- Function: Update knowledge with automatic evolution tracking
CREATE OR REPLACE FUNCTION update_knowledge_with_evolution(
    p_concept_id UUID,
    p_new_understanding TEXT,
    p_event_type evolution_event,
    p_reason TEXT,
    p_source_message_id UUID,
    p_new_confidence FLOAT DEFAULT NULL
) RETURNS void AS $$
DECLARE
    v_previous_state TEXT;
    v_old_confidence FLOAT;
BEGIN
    -- Get current state
    SELECT current_understanding, confidence_score 
    INTO v_previous_state, v_old_confidence
    FROM knowledge_current 
    WHERE concept_id = p_concept_id;
    
    -- Update current knowledge
    UPDATE knowledge_current 
    SET current_understanding = p_new_understanding,
        confidence_score = COALESCE(p_new_confidence, confidence_score),
        last_updated = NOW()
    WHERE concept_id = p_concept_id;
    
    -- Record evolution
    INSERT INTO knowledge_evolution (
        concept_id, timestamp, event_type, previous_state, new_state, 
        reason, confidence_delta, source_message_id
    ) VALUES (
        p_concept_id, NOW(), p_event_type, v_previous_state, p_new_understanding,
        p_reason, COALESCE(p_new_confidence, v_old_confidence) - v_old_confidence, p_source_message_id
    );
END;
$$ LANGUAGE plpgsql;

-- ===========================================
-- INITIAL DATA
-- ===========================================

-- Categories for organization
INSERT INTO knowledge_current (concept_name, category, current_understanding, confidence_score, confidence_level)
VALUES 
    ('System Initialized', 'meta', 'Sistema de memória semântica inicializado', 1.0, 'very_high')
ON CONFLICT DO NOTHING;

-- Grant permissions (adjust as needed)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO your_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO your_user;
