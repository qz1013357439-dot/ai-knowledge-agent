-- ============================================================
-- Enterprise RAG — MySQL 建表脚本
-- 数据库名称: enterprise_rag
-- 字符集: utf8mb4
-- ============================================================

CREATE DATABASE IF NOT EXISTS enterprise_rag
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE enterprise_rag;

-- ============================================================
-- 1. users — 用户表
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    username        VARCHAR(50)     NOT NULL,
    password_hash   VARCHAR(255)    NOT NULL,
    display_name    VARCHAR(100)    NOT NULL,
    email           VARCHAR(255)    NULL,
    role            VARCHAR(20)     NOT NULL DEFAULT 'employee' COMMENT 'admin | employee',
    department      VARCHAR(128)    NULL,
    is_active       TINYINT(1)      NOT NULL DEFAULT 1,
    last_login_at   DATETIME        NULL,
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at      DATETIME        NULL COMMENT '软删除',
    UNIQUE KEY uk_username (username),
    UNIQUE KEY uk_email (email),
    INDEX idx_role (role),
    INDEX idx_deleted_at (deleted_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='用户表';

-- ============================================================
-- 2. conversations — 对话会话表
-- ============================================================
CREATE TABLE IF NOT EXISTS conversations (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id         BIGINT UNSIGNED NOT NULL,
    title           VARCHAR(200)    NULL COMMENT '会话标题',
    message_count   INT UNSIGNED    NOT NULL DEFAULT 0,
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at      DATETIME        NULL COMMENT '软删除',
    INDEX idx_user_id (user_id),
    INDEX idx_updated_at (updated_at),
    CONSTRAINT fk_conversations_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='对话会话表';

-- ============================================================
-- 3. chat_history — 聊天消息表
-- ============================================================
CREATE TABLE IF NOT EXISTS chat_history (
    id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    conversation_id  BIGINT UNSIGNED NOT NULL,
    user_id          BIGINT UNSIGNED NOT NULL,
    role             VARCHAR(20)     NOT NULL COMMENT 'user | assistant | tool',
    content          TEXT            NOT NULL,
    tool_name        VARCHAR(100)    NULL,
    tool_result      TEXT            NULL,
    token_count      INT UNSIGNED    NULL COMMENT 'Token 消耗数',
    retrieved_docs   JSON            NULL COMMENT '检索到的文档片段',
    created_at       DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_conversation_id (conversation_id),
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at),
    CONSTRAINT fk_chat_history_conversation
        FOREIGN KEY (conversation_id) REFERENCES conversations (id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_chat_history_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='聊天消息表';

-- ============================================================
-- 4. documents — 文档表
-- ============================================================
CREATE TABLE IF NOT EXISTS documents (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    filename        VARCHAR(500)    NOT NULL,
    file_type       VARCHAR(20)     NOT NULL COMMENT 'pdf | docx | txt',
    file_size       BIGINT UNSIGNED NULL COMMENT '字节数',
    file_path       VARCHAR(1000)   NULL COMMENT '服务端存储路径',
    file_hash       CHAR(64)        NULL COMMENT 'SHA‑256',
    chunk_count     INT UNSIGNED    NULL COMMENT '切分后文本块数',
    status          VARCHAR(30)     NOT NULL DEFAULT 'uploading' COMMENT 'uploading | processing | completed | failed',
    error_message   TEXT            NULL,
    uploaded_by     BIGINT UNSIGNED NOT NULL,
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at      DATETIME        NULL COMMENT '软删除',
    INDEX idx_status (status),
    INDEX idx_uploaded_by (uploaded_by),
    INDEX idx_created_at (created_at),
    UNIQUE KEY uk_file_hash (file_hash),
    CONSTRAINT fk_documents_user
        FOREIGN KEY (uploaded_by) REFERENCES users (id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='文档表';
