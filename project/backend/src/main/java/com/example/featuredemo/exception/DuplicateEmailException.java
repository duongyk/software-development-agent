package com.example.featuredemo.exception;

public class DuplicateEmailException extends RuntimeException {

	public DuplicateEmailException() {
		super("A user with this email already exists.");
	}

	public DuplicateEmailException(Throwable cause) {
		super("A user with this email already exists.", cause);
	}
}
