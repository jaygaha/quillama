-- =============================================
-- 1. USERS (User Management)
-- =============================================
CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT UNIQUE NOT NULL,
    display_name    TEXT,
    email           TEXT UNIQUE,
    password_hash   TEXT,
    avatar_url      TEXT,
    created_at      TEXT DEFAULT (datetime('now')),
    updated_at      TEXT DEFAULT (datetime('now')),
    settings        JSON DEFAULT '{}',          -- e.g. {"theme": "dark", "default_model": "llama3.1"}
    is_active       BOOLEAN DEFAULT TRUE
);

-- =============================================
-- 2. MODELS (Ollama model metadata)
-- =============================================
CREATE TABLE IF NOT EXISTS models (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    ollama_model_name   TEXT UNIQUE NOT NULL,   -- e.g. 'llama3.1:8b-instruct-q4_0'
    display_name        TEXT NOT NULL,
    model_family        TEXT,                     -- 'llama', 'mistral', 'phi', etc.
    parameter_size      TEXT,                     -- '8B', '70B'
    quantization        TEXT,                     -- 'Q4_0', 'Q5_K_M', etc.
    context_length      INTEGER DEFAULT 8192,
    is_vision_capable   BOOLEAN DEFAULT FALSE,
    last_pulled_at      TEXT,
    last_synced_at      TEXT,
    created_at          TEXT DEFAULT (datetime('now'))
);

-- =============================================
-- 3. MODEL_CONFIGURATIONS (Saved inference presets)
-- =============================================
CREATE TABLE IF NOT EXISTS model_configurations (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    config_name      TEXT NOT NULL,               -- 'Balanced', 'Creative', 'Code'
    model_id         INTEGER NOT NULL REFERENCES models(id) ON DELETE RESTRICT,
    user_id          INTEGER REFERENCES users(id) ON DELETE SET NULL,  -- NULL = global preset
    temperature      REAL DEFAULT 0.8,
    top_p            REAL DEFAULT 0.9,
    top_k            INTEGER DEFAULT 40,
    repeat_penalty   REAL DEFAULT 1.1,
    max_tokens       INTEGER,
    num_ctx          INTEGER DEFAULT 2048,        -- Ollama context size
    system_prompt    TEXT,
    stop_sequences   TEXT,                        -- JSON array stored as text
    is_public        BOOLEAN DEFAULT TRUE,        -- shared across users or private
    created_at       TEXT DEFAULT (datetime('now')),
    UNIQUE(config_name, user_id)
);

-- =============================================
-- 4. CHAT_SESSIONS (Chat sessions / threads)
-- =============================================
CREATE TABLE IF NOT EXISTS chat_sessions (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title               TEXT DEFAULT 'New Chat',
    model_config_id     INTEGER REFERENCES model_configurations(id) ON DELETE SET NULL,
    ollama_model_override TEXT,                   -- allows quick override without config
    created_at          TEXT DEFAULT (datetime('now')),
    updated_at          TEXT DEFAULT (datetime('now')),
    last_message_at     TEXT,
    is_pinned           BOOLEAN DEFAULT FALSE,
    is_archived         BOOLEAN DEFAULT FALSE,
    tags                TEXT,                     -- comma-separated or JSON
    metadata            JSON DEFAULT '{}',        -- e.g. {"folder": "Work", "shared": false}
    
    FOREIGN KEY (model_config_id) REFERENCES model_configurations(id)
);

-- =============================================
-- 5. MESSAGES (Message history)
-- =============================================
CREATE TABLE IF NOT EXISTS messages (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_session_id     INTEGER NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role                TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'system', 'tool')),
    content             TEXT NOT NULL,
    timestamp           TEXT DEFAULT (datetime('now')),
    token_count         INTEGER,                  -- optional, populated after generation
    metadata            JSON DEFAULT '{}',        -- tool_calls, images (base64 or file paths), reasoning, etc.
    parent_message_id   INTEGER REFERENCES messages(id),  -- for future branching / regenerate support
    created_at          TEXT DEFAULT (datetime('now'))
);

-- =============================================
-- INDEXES (critical for performance)
-- =============================================
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_models_name ON models(ollama_model_name);
CREATE INDEX IF NOT EXISTS idx_chat_sessions_user ON chat_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_sessions_updated ON chat_sessions(updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(chat_session_id);
CREATE INDEX IF NOT EXISTS idx_messages_timestamp ON messages(timestamp);
CREATE INDEX IF NOT EXISTS idx_messages_parent ON messages(parent_message_id);