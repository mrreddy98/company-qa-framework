package com.example.orders;

/** The order breaks a business rule. */
public final class OrderException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public OrderException(String message) {
        super(message);
    }
}
