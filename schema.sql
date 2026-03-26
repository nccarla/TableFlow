CREATE DATABASE IF NOT EXISTS tableflow
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE tableflow;

CREATE TABLE users (
    id            INT          NOT NULL AUTO_INCREMENT,
    username      VARCHAR(50)  NOT NULL,
    email         VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name     VARCHAR(100)     NULL,
    role          ENUM('waiter','manager') NOT NULL DEFAULT 'waiter',
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
                                        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT pk_users          PRIMARY KEY (id),
    CONSTRAINT uq_users_username UNIQUE (username),
    CONSTRAINT uq_users_email    UNIQUE (email)
);

CREATE TABLE menu_items (
    id            INT            NOT NULL AUTO_INCREMENT,
    name          VARCHAR(150)   NOT NULL,
    description   TEXT               NULL,
    price         DECIMAL(8, 2)  NOT NULL,
    category      VARCHAR(80)    NOT NULL,
    is_available  BOOLEAN        NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP
                                            ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT pk_menu_items PRIMARY KEY (id)
);

CREATE TABLE orders (
    id             INT            NOT NULL AUTO_INCREMENT,
    table_number   INT            NOT NULL,
    waiter_id      INT            NOT NULL,
    status         ENUM(
                     'received',
                     'preparing',
                     'ready',
                     'delivered',
                     'cancelled'
                   )              NOT NULL DEFAULT 'received',
    notes          TEXT               NULL,
    total_amount   DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    created_at     TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP
                                            ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT pk_orders       PRIMARY KEY (id),
    CONSTRAINT fk_order_waiter FOREIGN KEY (waiter_id)
        REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE order_items (
    id             INT           NOT NULL AUTO_INCREMENT,
    order_id       INT           NOT NULL,
    menu_item_id   INT           NOT NULL,
    quantity       INT           NOT NULL DEFAULT 1,
    unit_price     DECIMAL(8, 2) NOT NULL,
    notes          VARCHAR(255)      NULL,

    CONSTRAINT pk_order_items    PRIMARY KEY (id),
    CONSTRAINT fk_oi_order       FOREIGN KEY (order_id)
        REFERENCES orders(id)     ON DELETE CASCADE  ON UPDATE CASCADE,
    CONSTRAINT fk_oi_menu_item   FOREIGN KEY (menu_item_id)
        REFERENCES menu_items(id) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE notifications (
    id               INT          NOT NULL AUTO_INCREMENT,
    user_id          INT          NOT NULL,
    title            VARCHAR(255) NOT NULL,
    message          TEXT         NOT NULL,
    type             ENUM(
                       'order_received',
                       'order_ready',
                       'order_cancelled',
                       'general'
                     )            NOT NULL DEFAULT 'general',
    is_read          BOOLEAN      NOT NULL DEFAULT FALSE,
    related_order_id INT              NULL,
    created_at       TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_notifications       PRIMARY KEY (id),
    CONSTRAINT fk_notif_user          FOREIGN KEY (user_id)
        REFERENCES users(id)  ON DELETE CASCADE  ON UPDATE CASCADE,
    CONSTRAINT fk_notif_order         FOREIGN KEY (related_order_id)
        REFERENCES orders(id) ON DELETE SET NULL ON UPDATE CASCADE
);

CREATE INDEX idx_orders_waiter      ON orders (waiter_id);
CREATE INDEX idx_orders_status      ON orders (status);
CREATE INDEX idx_order_items_order  ON order_items (order_id);
CREATE INDEX idx_menu_available     ON menu_items (is_available, category);
CREATE INDEX idx_notif_user_unread  ON notifications (user_id, is_read);
